
from fintech_tools import execute_tool


def expect_error(test_name, tool_name, arguments, expected_text):

    try:
        execute_tool(tool_name, arguments)

        print(f"FAIL: {test_name} - Expected an error.")

    except (ValueError, TypeError) as exc:

        if expected_text in str(exc):
            print(f"PASS: {test_name}")
        else:
            print(f"FAIL: {test_name}")
            print(f"Actual error: {exc}")


print("\n========== TOOL VALIDATION TESTS ==========")


# TEST 1: Valid account request
result = execute_tool(
    "get_account_summary",
    {"account_id": "ACC1001"}
)

assert result["account_id"] == "ACC1001"
print("PASS: Valid account request")


# TEST 2: Unknown tool
expect_error(
    "Unknown tool",
    "delete_account",
    {},
    "is not allowed"
)


# TEST 3: Missing required argument
expect_error(
    "Missing account ID",
    "get_account_summary",
    {},
    "Missing required arguments"
)


# TEST 4: Unexpected argument
expect_error(
    "Unexpected argument",
    "get_account_summary",
    {
        "account_id": "ACC1001",
        "customer_password": "test"
    },
    "Unexpected arguments"
)


# TEST 5: Arguments must be a dictionary
expect_error(
    "Invalid arguments type",
    "get_account_summary",
    "ACC1001",
    "must be a dictionary"
)


# TEST 6: Optional argument should work
result = execute_tool(
    "get_recent_transactions",
    {"account_id": "ACC1001"}
)

assert isinstance(result, list)
print("PASS: Optional limit argument")


# TEST 7: Invalid limit should be rejected
expect_error(
    "Invalid transaction limit",
    "get_recent_transactions",
    {
        "account_id": "ACC1001",
        "limit": 20
    },
    "between 1 and 10"
)


print("\n========== VALIDATION TESTS COMPLETED ==========")