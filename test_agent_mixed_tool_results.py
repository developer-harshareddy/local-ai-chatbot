
from agent.agent_runner import run_fintech_agent


def test_agent_handles_mixed_tool_results():
    question = (
        "Get account details for ACC1001 and "
        "check transaction status of TXN9999"
    )

    result = run_fintech_agent(question)

    records = result.get("tool_execution_results", [])

    account_record = next(
        (
            record for record in records
            if record["tool_name"] == "get_account_summary"
        ),
        None
    )

    transaction_record = next(
        (
            record for record in records
            if record["tool_name"] == "get_transaction_status"
        ),
        None
    )

    # Verify both tools executed.
    assert len(records) == 2

    assert account_record is not None
    assert transaction_record is not None

    # Account lookup must succeed.
    assert account_record["status"] == "success"

    assert (
        account_record["result"]["available_balance"]
        == "45000.00"
    )

    # Unknown transaction must fail safely.
    assert transaction_record["status"] == "failed"

    assert "not found" in str(
        transaction_record["result"]
    ).lower()

    # The final response must preserve both outcomes.
    answer = result["answer"].lower()

    assert "45,000.00" in answer
    assert "not found" in answer
