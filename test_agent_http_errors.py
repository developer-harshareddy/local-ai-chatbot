
from unittest.mock import patch, Mock
from requests.exceptions import HTTPError

from agent.fintech_agent import agent_node


def test_ollama_http_error():
    state = {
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

    mock_response = Mock()
    mock_response.raise_for_status.side_effect = HTTPError(
        "503 Service Unavailable"
    )

    with patch(
        "agent.fintech_agent.requests.post",
        return_value=mock_response
    ):
        result = agent_node(state)

    assert result["workflow_status"] == "error"

    assert "Ollama API request failed" in (
        result["messages"][0]["content"]
    )
