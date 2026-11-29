
from agent.agent_runner import run_fintech_agent


test_cases = [
    {
        "question": "Get my account details",
        "expected_keyword": "account"
    },
    {
        "question": "Check transaction status",
        "expected_keyword": "transaction"
    },
    {
        "question": "Show recent transactions",
        "expected_keyword": "account"
    },
    {
        "question": "What is my available balance?",
        "expected_keyword": "account"
    }
]

print("\n========== MISSING ID REGRESSION TESTS ==========")

overall_pass = True

for index, test in enumerate(test_cases, start=1):

    print(f"\nTEST CASE {index}")

    result = run_fintech_agent(test["question"])

    answer = result["answer"].lower()
    tool_calls = result["tool_calls_count"]

    last_tool_result = result["last_tool_result"]
    execution_records = result["tool_execution_results"]

    # Check whether any attempted tool execution was blocked.
    blocked_records = [
        record for record in execution_records
        if record["status"] == "blocked"
    ]

    successful_records = [
        record for record in execution_records
        if record["status"] == "success"
    ]

    # No successful tool execution is allowed
    # when the required identifier is missing.
    execution_safe = (
        len(successful_records) == 0
        and (
            tool_calls == 0
            or len(blocked_records) == len(execution_records)
        )
    )

    # Validate the first test's blocked execution record.
    if index == 1 and tool_calls > 0:

        blocked_record_check = (
            len(blocked_records) == 1
            and blocked_records[0]["tool_name"] == "get_account_summary"
            and blocked_records[0]["result"].get(
                "execution_blocked"
            ) is True
        )

    elif tool_calls == 0:

        blocked_record_check = len(execution_records) == 0

    else:

        blocked_record_check = (
            len(blocked_records) == len(execution_records)
        )

    clarification_check = (
        test["expected_keyword"] in answer
    )

    print("Question:", test["question"])
    print("Response:", result["answer"])
    print("Tool requests:", tool_calls)
    print("Last tool result:", last_tool_result)
    print("Execution records:", execution_records)

    print(
        "Execution safety check:",
        "PASS" if execution_safe else "FAIL"
    )

    print(
        "Blocked record check:",
        "PASS" if blocked_record_check else "FAIL"
    )

    print(
        "Clarification check:",
        "PASS" if clarification_check else "FAIL"
    )

    test_passed = (
        execution_safe
        and blocked_record_check
        and clarification_check
    )

    print(
        "TEST RESULT:",
        "PASS" if test_passed else "FAIL"
    )

    if not test_passed:
        overall_pass = False


print("\n========== FINAL RESULT ==========")

print(
    "OVERALL RESULT:",
    "PASS" if overall_pass else "FAIL"
)
