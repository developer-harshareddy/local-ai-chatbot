

from deterministic_response import build_financial_response


print("\n========== DETERMINISTIC RESPONSE TESTS ==========")


# TEST 1: Successful account execution

success_records = [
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

success_response = build_financial_response(success_records)

assert success_response is not None
assert "ACC1001" in success_response
assert "₹45,000.00" in success_response

print("TEST 1: Successful account response - PASS")


# TEST 2: Failed transaction execution only

failed_records = [
    {
        "tool_name": "get_transaction_status",
        "arguments": {"transaction_id": "TXN9999"},
        "status": "failed",
        "result": {
            "error": "Transaction TXN9999 was not found."
        }
    }
]

failed_response = build_financial_response(failed_records)

assert failed_response is not None
assert "TXN9999" in failed_response
assert "not found" in failed_response.lower()
assert "Amount:" not in failed_response

print("TEST 2: Failed transaction response - PASS")


# TEST 3: Mixed success and failure

mixed_records = success_records + failed_records

mixed_response = build_financial_response(mixed_records)

assert mixed_response is not None
assert "ACC1001" in mixed_response
assert "TXN9999" in mixed_response
assert "₹45,000.00" in mixed_response
assert "not found" in mixed_response.lower()

print("TEST 3: Mixed execution response - PASS")


# TEST 4: Empty execution records

empty_response = build_financial_response([])

assert empty_response is None

print("TEST 4: Empty execution records - PASS")


# TEST 5: Invalid execution records

invalid_response = build_financial_response(None)

assert invalid_response is None

print("TEST 5: Invalid execution records - PASS")


print("\n========== FINAL RESULT ==========")
print("ALL TESTS PASSED")
