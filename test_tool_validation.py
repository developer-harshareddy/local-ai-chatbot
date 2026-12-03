
import pytest

from fintech_tools import execute_tool


def test_valid_account_request():
    result = execute_tool(
        "get_account_summary",
        {"account_id": "ACC1001"}
    )

    assert result["account_id"] == "ACC1001"


def test_unknown_tool_rejected():
    with pytest.raises(ValueError, match="is not allowed"):
        execute_tool("delete_account", {})


def test_missing_required_argument_rejected():
    with pytest.raises(ValueError, match="Missing required arguments"):
        execute_tool("get_account_summary", {})


def test_unexpected_argument_rejected():
    with pytest.raises(ValueError, match="Unexpected arguments"):
        execute_tool(
            "get_account_summary",
            {
                "account_id": "ACC1001",
                "customer_password": "test"
            }
        )


def test_arguments_must_be_dictionary():
    with pytest.raises(ValueError, match="must be a dictionary"):
        execute_tool("get_account_summary", "ACC1001")


def test_optional_transaction_limit():
    result = execute_tool(
        "get_recent_transactions",
        {"account_id": "ACC1001"}
    )

    assert isinstance(result, list)


def test_invalid_transaction_limit_rejected():
    with pytest.raises(ValueError, match="between 1 and 10"):
        execute_tool(
            "get_recent_transactions",
            {
                "account_id": "ACC1001",
                "limit": 20
            }
        )
