
import pytest

from agent.agent_runner import run_fintech_agent


@pytest.mark.parametrize(
    "question, expected_tool, expected_id, expected_error",
    [
        (
            "Get account details for ACC9999",
            "get_account_summary",
            "ACC9999",
            "was not found"
        ),
        (
            "Check transaction status of TXN9999",
            "get_transaction_status",
            "TXN9999",
            "was not found"
        ),
        (
            "Get account details for ACC1001",
            "get_account_summary",
            "ACC1001",
            None
        ),
        (
            "Check transaction status of TXN1002",
            "get_transaction_status",
            "TXN1002",
            None
        )
    ]
)
def test_agent_unknown_and_valid_ids(
    question,
    expected_tool,
    expected_id,
    expected_error
):
    result = run_fintech_agent(question)

    records = result.get("tool_execution_results", [])

    matching_records = [
        record for record in records
        if record.get("tool_name") == expected_tool
    ]

    # Exactly one matching tool execution is expected.
    assert len(matching_records) == 1

    record = matching_records[0]

    # Verify the requested identifier.
    assert expected_id in str(record.get("arguments", {}))

    if expected_error:
        # Unknown IDs must fail safely.
        assert record.get("status") == "failed"

        assert expected_error in str(record.get("result", {}))

        answer = result.get("answer", "")

        assert answer is not None
        assert "Available Balance:" not in answer
        assert "Status: PENDING" not in answer

    else:
        # Valid IDs must return successful tool results.
        assert record.get("status") == "success"

        assert not record.get("result", {}).get("error")

        assert expected_id in result.get("answer", "")
