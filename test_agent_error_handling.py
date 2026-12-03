
from unittest.mock import patch
from requests.exceptions import ConnectionError, Timeout

from agent.fintech_agent import agent_node


def make_state():
    return {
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


def test_ollama_connection_failure():
    with patch(
        "agent.fintech_agent.requests.post",
        side_effect=ConnectionError()
    ):
        result = agent_node(make_state())

    assert result["workflow_status"] == "error"
    assert "Unable to connect to Ollama" in (
        result["messages"][0]["content"]
    )


def test_ollama_timeout():
    with patch(
        "agent.fintech_agent.requests.post",
        side_effect=Timeout()
    ):
        result = agent_node(make_state())

    assert result["workflow_status"] == "error"
    assert "too long to respond" in (
        result["messages"][0]["content"]
    )


def test_invalid_ollama_response():
    with patch(
        "agent.fintech_agent.requests.post"
    ) as mock_post:
        mock_post.return_value.raise_for_status.return_value = None
        mock_post.return_value.json.return_value = {}

        result = agent_node(make_state())

    assert result["workflow_status"] == "error"
    assert "Invalid response" in (
        result["messages"][0]["content"]
    )
