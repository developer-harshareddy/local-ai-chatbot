
from agent.fintech_agent import tool_node


def test_tool_node_executes_transaction_status_tool():
    test_state = {
        "messages": [
            {
                "role": "user",
                "content": "Check transaction status of TXN1002"
            },
            {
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
        ],
        "tool_calls_count": 0,
        "last_tool_result": None,
        "tool_execution_results": [],
        "workflow_status": "processing"
    }

    result = tool_node(test_state)

    assert result["tool_calls_count"] == 1
    assert result["last_tool_result"]["transaction_id"] == "TXN1002"
    assert result["workflow_status"] == "tool_executed"

    assert len(result["messages"]) == 1
    assert result["messages"][0]["role"] == "tool"
