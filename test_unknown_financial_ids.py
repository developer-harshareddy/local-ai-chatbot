

from fintech_tools import execute_tool


def expect_unknown_id(test_name, tool_name, arguments, expected_text):

    try:
        result = execute_tool(tool_name, arguments)

        print(f"FAIL: {test_name} - Unexpected result: {result}")

    except ValueError as exc:

        if expected_text in str(exc):
            print(f"PASS: {test_name}")
        else:
            print(f"FAIL: {test_name}")
            print("Actual error:", exc)


print("\n========== UNKNOWN FINANCIAL ID TESTS ==========")


# TEST 1: Unknown account ID
expect_unknown_id(
    "Unknown account ID",
    "get_account_summary",
    {"account_id": "ACC9999"},
    "was not found"
)


# TEST 2: Unknown transaction ID
expect_unknown_id(
    "Unknown transaction ID",
    "get_transaction_status",
    {"transaction_id": "TXN9999"},
    "was not found"
)


# TEST 3: Unknown account in recent transactions
expect_unknown_id(
    "Unknown account in recent transactions",
    "get_recent_transactions",
    {"account_id": "ACC9999"},
    "was not found"
)


# TEST 4: Valid account ID
account = execute_tool(
    "get_account_summary",
    {"account_id": "ACC1001"}
)

assert account["account_id"] == "ACC1001"
assert account["available_balance"] == "45000.00"

print("PASS: Valid account returns correct data")


# TEST 5: Valid transaction ID
transaction = execute_tool(
    "get_transaction_status",
    {"transaction_id": "TXN1002"}
)

assert transaction["transaction_id"] == "TXN1002"
assert transaction["status"] == "PENDING"

print("PASS: Valid transaction returns correct data")


# TEST 6: Valid recent transactions
transactions = execute_tool(
    "get_recent_transactions",
    {"account_id": "ACC1001"}
)

assert isinstance(transactions, list)
assert len(transactions) == 2

print("PASS: Valid recent transactions returned")


print("\n========== FINAL RESULT ==========")
print("Unknown ID and valid ID checks completed.")
