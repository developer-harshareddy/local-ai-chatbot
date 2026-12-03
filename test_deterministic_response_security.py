from deterministic_response import build_financial_response


def test_unknown_account_returns_safe_message():
    records = [
        {
            "tool_name": "get_account_summary",
            "arguments": {"account_id": "ACC9999"},
            "status": "failed",
            "result": {
                "error": "Account ACC9999 was not found."
            }
        }
    ]

    response = build_financial_response(records)

    assert response is not None
    assert "ACC9999" in response
    assert "not found" in response.lower()
    assert "Available Balance" not in response


def test_unknown_transaction_returns_safe_message():
    records = [
        {
            "tool_name": "get_transaction_status",
            "arguments": {"transaction_id": "TXN9999"},
            "status": "failed",
            "result": {
                "error": "Transaction TXN9999 was not found."
            }
        }
    ]

    response = build_financial_response(records)

    assert response is not None
    assert "TXN9999" in response
    assert "not found" in response.lower()
    assert "Amount:" not in response


def test_valid_account_returns_financial_response():
    records = [
        {
            "tool_name": "get_account_summary",
            "arguments": {"account_id": "ACC1001"},
            "status": "success",
            "result": {
                "account_id": "ACC1001",
                "customer_id": "CUST1001",
                "account_type": "SAVINGS",
                "currency": "INR",
                "available_balance": "45000.00",
                "account_status": "ACTIVE"
            }
        }
    ]

    response = build_financial_response(records)

    assert response is not None
    assert "ACC1001" in response
    assert "45,000.00" in response


def test_valid_transaction_returns_financial_response():
    records = [
        {
            "tool_name": "get_transaction_status",
            "arguments": {"transaction_id": "TXN1002"},
            "status": "success",
            "result": {
                "transaction_id": "TXN1002",
                "account_id": "ACC1001",
                "amount": "2500.00",
                "currency": "INR",
                "transaction_type": "IMPS",
                "status": "PENDING",
                "description": "Money transfer"
            }
        }
    ]

    response = build_financial_response(records)

    assert response is not None
    assert "TXN1002" in response
    assert "PENDING" in response