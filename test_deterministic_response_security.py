

from deterministic_response import build_financial_response


print("\n========== DETERMINISTIC RESPONSE SECURITY TESTS ==========")


# TEST 1: Unknown account must not produce financial details.
unknown_account_records = [
    {
        "tool_name": "get_account_summary",
        "arguments": {"account_id": "ACC9999"},
        "status": "failed",
        "result": {
            "error": "Account ACC9999 was not found."
        }
    }
]

response = build_financial_response(unknown_account_records)

assert response is None

print("PASS: Unknown account produces no financial response")


# TEST 2: Unknown transaction must not produce transaction details.
unknown_transaction_records = [
    {
        "tool_name": "get_transaction_status",
        "arguments": {"transaction_id": "TXN9999"},
        "status": "failed",
        "result": {
            "error": "Transaction TXN9999 was not found."
        }
    }
]

response = build_financial_response(unknown_transaction_records)

assert response is None

print("PASS: Unknown transaction produces no financial response")


# TEST 3: Valid account can produce a deterministic response.
valid_account_records = [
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

response = build_financial_response(valid_account_records)

assert response is not None
assert "ACC1001" in response
assert "45,000.00" in response

print("PASS: Valid account produces financial response")


# TEST 4: Valid transaction can produce a deterministic response.
valid_transaction_records = [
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

response = build_financial_response(valid_transaction_records)

assert response is not None
assert "TXN1002" in response
assert "PENDING" in response

print("PASS: Valid transaction produces financial response")


print("\n========== FINAL RESULT ==========")
print("All deterministic response security checks completed.")

