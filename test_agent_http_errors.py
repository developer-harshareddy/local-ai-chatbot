
from unittest.mock import patch, Mock

from requests.exceptions import HTTPError

from agent.fintech_agent import agent_node


state = {
    "messages": [
        {
            "role": "user",
            "content": "Get account details for ACC1001"
        }
    ]
}


print("\n========== HTTP ERROR TEST ==========")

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

print("PASS: HTTP error handled successfully")

print("\n========== TEST COMPLETED ==========")