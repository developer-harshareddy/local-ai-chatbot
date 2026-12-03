
from unittest.mock import patch

from agent.graph import fintech_agent


def create_initial_state(question):
    return {
        "messages": [
            {
                "role": "user",
                "content": question
            }
        ],
        "tool_calls_count": 0,
        "last_tool_result": None,
        "workflow_status": "started"
    }


def test_agent_executes_transaction_status_tool():
    state = create_initial_state(
        "Check transaction status of TXN1002"
    )

    result = fintech_agent.invoke(state)

    assert result["tool_calls_count"] == 1
    assert result["workflow_status"] == "completed"

    execution_records = result["tool_execution_results"]

    assert len(execution_records) == 1

    record = execution_records[0]

    assert record["tool_name"] == "get_transaction_status"
    assert record["arguments"]["transaction_id"] == "TXN1002"
    assert record["status"] == "success"

    assert record["result"]["transaction_id"] == "TXN1002"
    assert record["result"]["status"] == "PENDING"


def test_agent_answers_banking_education_without_financial_tool():
    state = create_initial_state(
        "What is the difference between savings and current accounts?"
    )

    mock_response = {
        "message": {
            "role": "assistant",
            "content": (
                "A savings account is generally intended for saving money, "
                "while a current account is generally intended for "
                "frequent business transactions."
            )
        }
    }

    with patch(
        "agent.fintech_agent.requests.post"
    ) as mock_ollama:

        mock_ollama.return_value.json.return_value = mock_response
        mock_ollama.return_value.raise_for_status.return_value = None

        result = fintech_agent.invoke(state)

    assert result["tool_calls_count"] == 0
    assert result["workflow_status"] == "completed"
    assert result.get("tool_execution_results", []) == []

    assert mock_ollama.called

    final_messages = [
        message
        for message in result["messages"]
        if message.get("role") == "assistant"
        and message.get("content")
        and not message.get("tool_calls")
    ]

    assert final_messages
    assert "savings account" in final_messages[-1]["content"].lower()
