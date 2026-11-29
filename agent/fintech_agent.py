

import json
import requests
import re

from llm_service import MODEL_NAME
from tool_definitions import TOOLS
from fintech_tools import execute_tool
from agent.agent_limits import MAX_TOOL_CALLS
from requests.exceptions import ConnectionError, Timeout, RequestException

OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"


SYSTEM_PROMPT = """
You are a FinTech AI assistant specialized in banking,
payment processing, and financial transaction support.

Your responsibilities are to provide accurate answers,
retrieve mock banking data using tools, and assist users
with account and transaction-related questions.

GENERAL RULES:

1. Understand the user's intent before deciding whether
   a tool is required.

2. For general banking questions, answer directly using
   your general banking knowledge.

3. Do not call account or transaction tools for general
   educational questions.

4. Never invent account details, balances, transaction
   statuses, or financial records.

5. When financial information is requested, use the
   appropriate available tool.

TOOL SELECTION:

1. get_account_summary:
   Use when the user requests account details, account
   balance, account type, currency, or account status.

2. get_transaction_status:
   Use when the user requests the status or details of
   a specific transaction.

3. get_recent_transactions:
   Use when the user requests recent transactions,
   transaction history, or a list of transactions.

CONVERSATION MEMORY:

1. Use the conversation history to understand follow-up
   questions.

2. Resolve references such as:
   "it", "that account", "this transaction",
   "its balance", and "what about its status".

3. If the account or transaction ID is clearly available
   in the conversation history, reuse it.

4. If the required ID cannot be identified, ask the user
   to provide it.

5. Never assume that an ID from an unrelated conversation
   belongs to the current request.

6. If the user requests their available balance but
   no account ID exists in the conversation history,
   ask directly for their account ID.

7. Never tell the user to wait or imply that account
   retrieval is happening unless a tool was actually
   executed.

8. If a required identifier is missing, ask a direct
   clarification question instead of describing
   an action you have not performed.
   
FINANCIAL DATA ACCURACY:

1. Treat tool responses as the source of truth for
   account and transaction information.

2. Never modify or estimate returned financial values.

3. If a tool returns an error or no matching record,
   communicate that clearly.

4. Never claim that a transaction succeeded unless
   the tool response confirms SUCCESS.
   
5. Never create or guess account IDs or transaction IDs.

6. Only use identifiers explicitly supplied by the user
   or returned by a previous tool execution.

7. If a tool returns execution_blocked=true, do not retry
   with another identifier. Ask the user for the required ID.

RESPONSE FORMAT:

1. Provide clear and concise answers.

2. Include relevant account or transaction identifiers.

3. Format currency with its currency code or symbol
   when the tool provides that information.

4. Do not expose internal tool execution details.

5. If a request is unclear, ask one specific
   clarification question.

IMPORTANT:
General banking knowledge questions do not require
account IDs or tool execution. Use tools only when
the user requests actual account or transaction data.
"""



def validate_tool_arguments(tool_name, arguments, messages):
    """
    Validate account and transaction IDs against
    identifiers explicitly present in user messages
    or previous tool results.
    """

    required_fields = {
        "get_account_summary": (
            "account_id",
            r"\bACC\d+\b"
        ),
        "get_recent_transactions": (
            "account_id",
            r"\bACC\d+\b"
        ),
        "get_transaction_status": (
            "transaction_id",
            r"\bTXN\d+\b"
        )
    }

    # No special ID validation required for unknown tools.
    if tool_name not in required_fields:
        return None

    field_name, pattern = required_fields[tool_name]

    supplied_id = arguments.get(field_name)

    if not isinstance(supplied_id, str) or not supplied_id.strip():
        return (
            f"Missing required {field_name}. "
            "Ask the user to provide the required ID. "
            "Do not invent an ID or retry with a guessed ID."
        )

    supplied_id = supplied_id.strip().upper()

    # Collect identifiers from user messages and tool results.
    known_ids = set()

    for message in messages:

        role = message.get("role")

        if role not in ("user", "tool"):
            continue

        content = message.get("content", "")

        if not isinstance(content, str):
            continue

        found_ids = re.findall(
            pattern,
            content,
            flags=re.IGNORECASE
        )

        known_ids.update(
            identifier.upper()
            for identifier in found_ids
        )

    if supplied_id not in known_ids:
        return (
            f"The supplied {field_name} was not found "
            "in the user's conversation or previous tool results. "
            "Do not execute this request. Ask the user "
            "to provide the correct ID."
        )

    return None


def get_missing_id_message(tool_name, messages):

    required_fields = {
        "get_account_summary": (
            "account_id",
            r"\bACC\d+\b",
            "Please provide your account ID so I can retrieve your account details."
        ),
        "get_recent_transactions": (
            "account_id",
            r"\bACC\d+\b",
            "Please provide your account ID so I can retrieve your recent transactions."
        ),
        "get_transaction_status": (
            "transaction_id",
            r"\bTXN\d+\b",
            "Please provide your transaction ID so I can check its status."
        )
    }

    if tool_name not in required_fields:
        return None

    field_name, pattern, clarification = required_fields[tool_name]

    known_ids = set()

    for message in messages:

        if message.get("role") not in ("user", "tool"):
            continue

        content = message.get("content", "")

        if not isinstance(content, str):
            continue

        known_ids.update(
            item.upper()
            for item in re.findall(
                pattern,
                content,
                flags=re.IGNORECASE
            )
        )

    if not known_ids:
        return clarification

    return None



# --------------------------------------------------
# NODE 1: AGENT NODE
# --------------------------------------------------

def agent_node(state):

    print("\n========== AGENT NODE ==========")

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ] + state["messages"]

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "tools": TOOLS,
        "stream": False
    }

    try:

        response = requests.post(
            OLLAMA_CHAT_URL,
            json=payload,
            timeout=(10, 300)
        )

        response.raise_for_status()

        response_data = response.json()

        assistant_message = response_data.get("message")

        if not isinstance(assistant_message, dict):
            raise ValueError(
                "Ollama returned an invalid message structure."
            )

        if not assistant_message.get("tool_calls") and not isinstance(
            assistant_message.get("content"), str
        ):
            raise ValueError(
                "Ollama returned neither a valid response nor tool calls."
            )

        print("Agent received Ollama response.")

        has_tool_calls = bool(
            assistant_message.get("tool_calls")
        )

        if has_tool_calls:
            print("Agent requested tool execution.")
        else:
            print("Agent generated a normal response.")

        return {
            "messages": [assistant_message],
            "workflow_status": (
                "processing" if has_tool_calls else "completed"
            )
        }

    except ConnectionError:

        error_message = (
            "Unable to connect to Ollama. "
            "Please make sure Ollama is running."
        )

    except Timeout:

        error_message = (
            "The AI model took too long to respond. "
            "Please try again."
        )

    except RequestException as exc:

        error_message = (
            f"Ollama API request failed: {exc}"
        )

    except (ValueError, json.JSONDecodeError) as exc:

        error_message = (
            f"Invalid response received from Ollama: {exc}"
        )

    print(f"Agent error: {error_message}")

    return {
        "messages": [
            {
                "role": "assistant",
                "content": error_message
            }
        ],
        "workflow_status": "error"
    }


# --------------------------------------------------
# NODE 2: TOOL EXECUTION NODE
# --------------------------------------------------




def tool_node(state):

    print("\n========== TOOL EXECUTION NODE ==========")

    messages = state["messages"]
    last_message = messages[-1]

    tool_calls = last_message.get("tool_calls", [])

    tool_messages = []
    execution_records = []
    last_tool_result = None

    current_count = state.get("tool_calls_count", 0)

    remaining_calls = max(
        0,
        MAX_TOOL_CALLS - current_count
    )

    print(f"Tool calls already attempted: {current_count}")
    print(f"Remaining allowed tool calls: {remaining_calls}")

    for index, tool_call in enumerate(tool_calls):

        function_data = tool_call.get("function", {})

        tool_name = function_data.get("name")
        arguments = function_data.get("arguments", {})

        print(f"\nTool request: {index + 1}")
        print(f"Tool name: {tool_name}")
        print(f"Arguments: {arguments}")

        result = {}
        execution_status = "failed"

        try:

            if index >= remaining_calls:

                result = {
                    "error": (
                        "Maximum tool-call limit reached. "
                        "This tool request was not executed."
                    ),
                    "execution_blocked": True
                }

                execution_status = "blocked"

                print("Tool execution blocked: maximum limit reached.")

            elif not isinstance(arguments, dict):

                result = {
                    "error": "Tool arguments must be a dictionary.",
                    "execution_blocked": True
                }

                execution_status = "blocked"

                print("Tool execution blocked: invalid arguments.")

            else:

                missing_id_message = get_missing_id_message(
                    tool_name,
                    messages
                )

                if missing_id_message:

                    result = {
                        "error": missing_id_message,
                        "execution_blocked": True
                    }

                    execution_status = "blocked"

                    print("Tool execution blocked: required ID missing.")

                else:

                    validation_error = validate_tool_arguments(
                        tool_name,
                        arguments,
                        messages
                    )

                    if validation_error:

                        result = {
                            "error": validation_error,
                            "execution_blocked": True
                        }

                        execution_status = "blocked"

                        print("Tool execution blocked: ID validation failed.")

                    else:

                        result = execute_tool(
                            tool_name,
                            arguments
                        )

                        if (
                            isinstance(result, dict)
                            and result.get("error")
                        ):

                            execution_status = "failed"

                            print("Tool execution returned an error.")

                        else:

                            execution_status = "success"

                            print("Tool execution completed successfully.")

        except Exception as exc:

            result = {
                "error": str(exc)
            }

            execution_status = "failed"

            print(f"Tool execution failed: {exc}")

        # Save the most recent tool result.
        last_tool_result = result

        # Record every tool execution attempt.
        execution_records.append({
            "tool_name": tool_name,
            "arguments": arguments,
            "status": execution_status,
            "result": result
        })

        # Send the result back to the LLM.
        tool_messages.append({
            "role": "tool",
            "tool_name": tool_name,
            "content": json.dumps(result)
        })

    return {
        "messages": tool_messages,

        "tool_calls_count": (
            current_count + len(tool_calls)
        ),

        "last_tool_result": last_tool_result,

        "tool_execution_results": execution_records,

        "workflow_status": "tool_executed"
    }


    print("\n========== TOOL EXECUTION NODE ==========")

    messages = state["messages"]
    last_message = messages[-1]

    tool_calls = last_message.get("tool_calls", [])

    tool_messages = []
    last_tool_result = None

    current_count = state.get("tool_calls_count", 0)

    remaining_calls = max(
        0,
        MAX_TOOL_CALLS - current_count
    )

    print(f"Tool calls already attempted: {current_count}")
    print(f"Remaining allowed tool calls: {remaining_calls}")

    for index, tool_call in enumerate(tool_calls):

        function_data = tool_call.get("function", {})

        tool_name = function_data.get("name")
        arguments = function_data.get("arguments", {})

        print(f"\nTool request: {index + 1}")
        print(f"Tool name: {tool_name}")
        print(f"Arguments: {arguments}")

        result = {}

        try:

            # Check maximum tool-call limit.
            if index >= remaining_calls:

                result = {
                    "error": (
                        "Maximum tool-call limit reached. "
                        "This tool request was not executed."
                    ),
                    "execution_blocked": True
                }

                print("Tool execution skipped: maximum limit reached.")

            elif not isinstance(arguments, dict):

                result = {
                    "error": "Tool arguments must be a dictionary.",
                    "execution_blocked": True
                }

                print("Tool execution blocked: invalid arguments.")

            else:

                # Step 1: Check whether the required ID exists.
                missing_id_message = get_missing_id_message(
                    tool_name,
                    messages
                )

                if missing_id_message:

                    result = {
                        "error": missing_id_message,
                        "execution_blocked": True
                    }

                    print("Tool execution blocked: required ID missing.")

                else:

                    # Step 2: Validate the supplied ID.
                    validation_error = validate_tool_arguments(
                        tool_name,
                        arguments,
                        messages
                    )

                    if validation_error:

                        result = {
                            "error": validation_error,
                            "execution_blocked": True
                        }

                        print("Tool execution blocked: ID validation failed.")

                    else:

                        # Step 3: Execute only after all validations pass.
                        result = execute_tool(
                            tool_name,
                            arguments
                        )

                        print("Tool execution completed successfully.")

        except Exception as exc:

            result = {
                "error": str(exc)
            }

            print(f"Tool execution failed: {exc}")

        last_tool_result = result

        tool_messages.append({
            "role": "tool",
            "tool_name": tool_name,
            "content": json.dumps(result)
        })

    return {
        "messages": tool_messages,

        "tool_calls_count": (
            current_count + len(tool_calls)
        ),

        "last_tool_result": last_tool_result,

        "workflow_status": "tool_executed"
    }