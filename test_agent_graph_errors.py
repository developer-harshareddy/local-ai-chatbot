
from unittest.mock import patch

from requests.exceptions import ConnectionError

from agent.graph import fintech_agent


print("\n========== LANGGRAPH ERROR TEST ==========")

initial_state = {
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

print("PASS: Graph stopped after Ollama connection failure")

print("Workflow status:", result["workflow_status"])

print("Tool calls:", result["tool_calls_count"])

print("\n========== TEST COMPLETED ==========")