

import json
import requests

from llm_service import MODEL_NAME
from tool_definitions import TOOLS
from fintech_tools import execute_tool
from agent.agent_limits import MAX_TOOL_CALLS
from requests.exceptions import ConnectionError, Timeout, RequestException

OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"

SYSTEM_PROMPT = """
You are a FinTech AI assistant.

You can answer general questions and use the available
banking tools to retrieve account and transaction information.

Rules:
1. Use tools when the user asks for account or transaction information.
2. Never invent account balances or transaction details.
3. Use only the information returned by the Python tools.
4. After receiving tool results, explain them clearly.
5. If a tool returns an error, communicate that error to the user.
6. Use conversation history to understand follow-up questions.
7. Resolve references such as "it", "that account", and "that transaction"
   using previous messages.
8. If an account ID or transaction ID cannot be identified from the
   conversation, ask the user for clarification instead of guessing.
"""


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
    last_tool_result = None

    current_count = state.get("tool_calls_count", 0)

    # Calculate how many more tool calls are permitted.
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

        # Reject requests exceeding the configured limit.
        if index >= remaining_calls:

            result = {
                "error": (
                    "Maximum tool-call limit reached. "
                    "This tool request was not executed."
                )
            }

            print("Tool execution skipped: maximum limit reached.")

        else:

            try:

                if not isinstance(arguments, dict):
                    raise ValueError(
                        "Tool arguments must be a dictionary."
                    )

                result = execute_tool(
                    tool_name,
                    arguments
                )

                print("Tool execution completed.")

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

        # Count all attempted requests, including rejected requests.
        "tool_calls_count": (
            current_count + len(tool_calls)
        ),

        "last_tool_result": last_tool_result,

        "workflow_status": "tool_executed"
    }
