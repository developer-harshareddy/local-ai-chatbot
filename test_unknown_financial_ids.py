
import pytest

from fintech_tools import execute_tool


@pytest.mark.parametrize(
    "tool_name, arguments",
    [
        (
            "get_account_summary",
            {"account_id": "ACC9999"}
        ),
        (
            "get_transaction_status",
            {"transaction_id": "TXN9999"}
        ),
        (
            "get_recent_transactions",
            {"account_id": "ACC9999"}
        )
    ]
)
def test_unknown_financial_ids_rejected(tool_name, arguments):
    with pytest.raises(ValueError, match="was not found"):
        execute_tool(tool_name, arguments)


def test_valid_account_returns_correct_data():
    account = execute_tool(
        "get_account_summary",
        {"account_id": "ACC1001"}
    )

    assert account["account_id"] == "ACC1001"
    assert account["available_balance"] == "45000.00"


def test_valid_transaction_returns_correct_data():
    transaction = execute_tool(
        "get_transaction_status",
        {"transaction_id": "TXN1002"}
    )

    assert transaction["transaction_id"] == "TXN1002"
    assert transaction["status"] == "PENDING"


def test_valid_recent_transactions_returned():
    transactions = execute_tool(
        "get_recent_transactions",
        {"account_id": "ACC1001"}
    )

    assert isinstance(transactions, list)
    assert len(transactions) == 2
