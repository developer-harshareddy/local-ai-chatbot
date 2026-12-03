
from unittest.mock import patch
from requests.exceptions import ConnectionError

from agent.graph import fintech_agent


def test_graph_stops_after_ollama_connection_failure():
    initial_state = {
        "messages": [
            {
                "role": "user",
                "content": (
                    "Write a short fictional story about "
                    "a robot learning to paint."
                )
            }
        ],
        "tool_calls_count": 0,
        "last_tool_result": None,
        "workflow_status": "started"
    }

    with patch(
        "agent.fintech_agent.requests.post",
        side_effect=ConnectionError()
    ):
        result = fintech_agent.invoke(initial_state)

    assert result["workflow_status"] == "error"

    assert "Unable to connect to Ollama" in (
        result["messages"][-1]["content"]
    )

    assert result["tool_calls_count"] == 0
