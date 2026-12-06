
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
