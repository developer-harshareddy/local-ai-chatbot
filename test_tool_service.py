
from unittest.mock import Mock, call

import tool_service


def test_chat_with_tools_executes_tool_and_returns_final_response(
    monkeypatch
):
    # Mock Ollama's first response: request a transaction tool.
    first_response = Mock()
    first_response.json.return_value = {
        "message": {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {
                    "function": {
                        "name": "get_transaction_status",
                        "arguments": {
                            "transaction_id": "TXN1002"
                        }
                    }
                }
            ]
        }
    }

    # Mock Ollama's second response: final answer.
    second_response = Mock()
    second_response.json.return_value = {
        "message": {
            "role": "assistant",
            "content": "Transaction TXN1002 is currently PENDING."
        }
    }

    post_mock = Mock(
        side_effect=[first_response, second_response]
    )

    monkeypatch.setattr(tool_service.requests, "post", post_mock)

    # Mock Python tool execution.
    execute_tool_mock = Mock(
        return_value={
            "transaction_id": "TXN1002",
            "status": "PENDING"
        }
    )

    monkeypatch.setattr(
        tool_service,
        "execute_tool",
        execute_tool_mock
    )

    # Execute the service.
    answer = tool_service.chat_with_tools(
        "Check the transaction status of TXN1002"
    )

    # Verify the final answer.
    assert answer == "Transaction TXN1002 is currently PENDING."

    # Verify Python executed the correct tool.
    execute_tool_mock.assert_called_once_with(
        tool_name="get_transaction_status",
        arguments={"transaction_id": "TXN1002"}
    )

    # Verify Ollama was called twice.
    assert post_mock.call_count == 2

    # Verify the second request contains the tool result.
    second_payload = post_mock.call_args_list[1].kwargs["json"]

    tool_messages = [
        message
        for message in second_payload["messages"]
        if message["role"] == "tool"
    ]

    assert len(tool_messages) == 1
    assert tool_messages[0]["tool_name"] == "get_transaction_status"
    assert "TXN1002" in tool_messages[0]["content"]
    assert "PENDING" in tool_messages[0]["content"]
