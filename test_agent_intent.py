
from unittest.mock import patch

import pytest

from agent.agent_runner import run_fintech_agent

@pytest.mark.parametrize(
    "question, expected_tool_calls",
    [
        ("What is a savings account?", 0),
        ("Get account details for ACC1001", 1),
        ("Show recent transactions for ACC1001", 1),
        ("Show my account balance for ACC1001", 1),
        ("Check transaction status of TXN1002", 1),
    ]
)
def test_agent_intent_routing(question, expected_tool_calls):
    result = run_fintech_agent(question)

    assert result["tool_calls_count"] == expected_tool_calls

    if expected_tool_calls == 1:
        assert result["workflow_status"] == "completed"
        assert len(result["tool_execution_results"]) == 1
        assert result["tool_execution_results"][0]["status"] == "success"
    else:
        assert result["answer"].strip()
        assert result["workflow_status"] == "completed"

def test_deterministic_financial_request_does_not_call_ollama():
    question = "Get account details for ACC1001"

    with patch(
        "ollama_client.requests.post"
    ) as mock_ollama:
        result = run_fintech_agent(question)

    mock_ollama.assert_not_called()

    assert result["workflow_status"] == "completed"
    assert result["tool_calls_count"] == 1
    assert len(result["tool_execution_results"]) == 1
    assert result["tool_execution_results"][0]["status"] == "success"