
from unittest.mock import patch

from requests.exceptions import ConnectionError, Timeout

from agent.fintech_agent import agent_node


state = {
    "messages": [
        {
            "role": "user",
            "content": "Get account details for ACC1001"
        }
    ],
    "tool_calls_count": 0,
    "last_tool_result": None,
    "workflow_status": "started"
}


print("\n========== AGENT ERROR HANDLING TESTS ==========")


# TEST 1: Ollama connection failure
with patch(
    "agent.fintech_agent.requests.post",
    side_effect=ConnectionError()
):

    result = agent_node(state)

    assert result["workflow_status"] == "error"

    assert "Unable to connect to Ollama" in (
        result["messages"][0]["content"]
    )

    print("PASS: Ollama connection failure handled")


# TEST 2: Ollama timeout
with patch(
    "agent.fintech_agent.requests.post",
    side_effect=Timeout()
):

    result = agent_node(state)

    assert result["workflow_status"] == "error"

    assert "too long to respond" in (
        result["messages"][0]["content"]
    )

    print("PASS: Ollama timeout handled")


# TEST 3: Invalid response structure
with patch(
    "agent.fintech_agent.requests.post"
) as mock_post:

    mock_post.return_value.raise_for_status.return_value = None
    mock_post.return_value.json.return_value = {}

    result = agent_node(state)

    assert result["workflow_status"] == "error"

    assert "Invalid response" in (
        result["messages"][0]["content"]
    )

    print("PASS: Invalid Ollama response handled")


print("\n========== ERROR HANDLING TESTS COMPLETED ==========")