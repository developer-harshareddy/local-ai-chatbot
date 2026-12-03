
import pytest

from agent.agent_runner import run_fintech_agent


@pytest.mark.parametrize(
    "question, expected_keyword",
    [
        ("Get my account details", "account"),
        ("Check transaction status", "transaction"),
        ("Show recent transactions", "account"),
        ("What is my available balance?", "account"),
    ]
)
def test_agent_requires_identifier(
    question,
    expected_keyword
):
    result = run_fintech_agent(question)

    answer = result["answer"].lower()

    tool_calls = result["tool_calls_count"]

    execution_records = result["tool_execution_results"]

    blocked_records = [
        record for record in execution_records
        if record["status"] == "blocked"
    ]

    successful_records = [
        record for record in execution_records
        if record["status"] == "success"
    ]

    # No financial tool may successfully execute
    # without the required identifier.
    assert len(successful_records) == 0

    # Any attempted execution must be blocked.
    assert (
        tool_calls == 0
        or len(blocked_records) == len(execution_records)
    )

    # The agent must request clarification.
    assert expected_keyword in answer

    # Validate blocked execution records.
    if tool_calls > 0:
        assert len(blocked_records) == len(execution_records)

        for record in blocked_records:
            assert record["result"].get(
                "execution_blocked"
            ) is True
