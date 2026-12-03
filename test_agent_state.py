
from agent.agent_state import AgentState


def test_agent_state_initial_values():
    test_state: AgentState = {
        "messages": [
            {
                "role": "user",
                "content": "Check transaction status of TXN1002"
            }
        ],
        "tool_calls_count": 0,
        "last_tool_result": None,
        "tool_execution_results": [],
        "workflow_status": "started"
    }

    assert len(test_state["messages"]) == 1
    assert test_state["messages"][0]["role"] == "user"
    assert test_state["tool_calls_count"] == 0
    assert test_state["last_tool_result"] is None
    assert test_state["tool_execution_results"] == []
    assert test_state["workflow_status"] == "started"
