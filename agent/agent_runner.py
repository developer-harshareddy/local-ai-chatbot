
from agent.graph import fintech_agent

from deterministic_response import build_financial_response


def run_fintech_agent(question, conversation_history=None):

    if conversation_history is None:
        conversation_history = []

    # Add the current user question to previous conversation.
    input_messages = conversation_history + [
        {
            "role": "user",
            "content": question
        }
    ]

    initial_state = {
        "messages": input_messages,
        "tool_calls_count": 0,
        "last_tool_result": None,
        "tool_execution_results": [],
        "workflow_status": "started"
    }

    # Execute the LangGraph workflow.
    result = fintech_agent.invoke(initial_state)

    # Extract successful financial tool execution records.
    execution_records = result.get(
        "tool_execution_results",
        []
    )

    # Build a deterministic response from validated financial data.
    deterministic_answer = build_financial_response(
        execution_records
    )

    # Use deterministic financial response when available.
    if deterministic_answer is not None:

        final_answer = deterministic_answer

    else:

        # Otherwise, use the final assistant response from LangGraph.
        final_answer = ""

        for message in reversed(result["messages"]):

            if (
                message.get("role") == "assistant"
                and message.get("content")
                and not message.get("tool_calls")
            ):
                final_answer = message["content"]
                break

    # Maintain clean conversational history.
    updated_history = conversation_history + [
        {
            "role": "user",
            "content": question
        },
        {
            "role": "assistant",
            "content": final_answer
        }
    ]

    return {
        "answer": final_answer,
        "history": updated_history,
        "tool_calls_count": result["tool_calls_count"],
        "last_tool_result": result["last_tool_result"],
        "tool_execution_results": execution_records,
        "workflow_status": result["workflow_status"]
    }
