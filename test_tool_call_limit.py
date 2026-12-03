
from agent.fintech_agent import tool_node
from agent.agent_limits import MAX_TOOL_CALLS


def test_tool_node_enforces_maximum_call_limit():
    state = {
        "messages": [
            {
                "role": "user",
                "content": (
                    "Check transaction TXN1002 "
                    "and get account details for ACC1001."
                )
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
                    },
                    {
                        "function": {
                            "name": "get_account_summary",
                            "arguments": {
                                "account_id": "ACC1001"
                            }
                        }
                    }
                ]
            }
        ],
        "tool_calls_count": MAX_TOOL_CALLS - 1,
        "last_tool_result": None,
        "tool_execution_results": [],
        "workflow_status": "processing"
    }

    result = tool_node(state)

    # Only the first tool should execute.
    assert result["tool_calls_count"] == MAX_TOOL_CALLS + 1

    assert len(result["messages"]) == 2

    assert "TXN1002" in result["messages"][0]["content"]

    assert "Maximum tool-call limit reached" in (
        result["messages"][1]["content"]
    )

    assert result["last_tool_result"]["error"].startswith(
        "Maximum tool-call limit reached"
    )
