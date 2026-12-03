

from agent.agent_runner import run_fintech_agent


test_cases = [
    {
        "name": "Unknown account",
        "question": "Get account details for ACC9999",
        "expected_tool": "get_account_summary",
        "expected_id": "ACC9999",
        "expected_error": "was not found"
    },
    {
        "name": "Unknown transaction",
        "question": "Check transaction status of TXN9999",
        "expected_tool": "get_transaction_status",
        "expected_id": "TXN9999",
        "expected_error": "was not found"
    },
    {
        "name": "Valid account",
        "question": "Get account details for ACC1001",
        "expected_tool": "get_account_summary",
        "expected_id": "ACC1001",
        "expected_error": None
    },
    {
        "name": "Valid transaction",
        "question": "Check transaction status of TXN1002",
        "expected_tool": "get_transaction_status",
        "expected_id": "TXN1002",
        "expected_error": None
    }
]


print("\n========== AGENT UNKNOWN ID SECURITY TESTS ==========")

overall_pass = True

for test in test_cases:

    print("\nTEST:", test["name"])

    result = run_fintech_agent(test["question"])

    records = result.get("tool_execution_results", [])

    matching_records = [
        record for record in records
        if record.get("tool_name") == test["expected_tool"]
    ]

    tool_record_check = len(matching_records) == 1

    if tool_record_check:
        record = matching_records[0]
        identifier_check = (
            test["expected_id"]
            in str(record.get("arguments", {}))
        )
    else:
        record = {}
        identifier_check = False

    if test["expected_error"]:

        status_check = (
            record.get("status") == "failed"
        )

        error_check = (
            test["expected_error"]
            in str(record.get("result", {}))
        )

        no_fabricated_data_check = (
            result.get("answer") is not None
            and "Available Balance:" not in result["answer"]
            and "Status: PENDING" not in result["answer"]
        )

    else:

        status_check = (
            record.get("status") == "success"
        )

        error_check = not record.get("result", {}).get("error")

        no_fabricated_data_check = (
            test["expected_id"] in result["answer"]
        )

    print("Question:", test["question"])
    print("Tool execution records:", records)
    print("Final answer:", result["answer"])

    checks = {
        "Tool record check": tool_record_check,
        "Identifier check": identifier_check,
        "Execution status check": status_check,
        "Result validation check": error_check,
        "Final response check": no_fabricated_data_check
    }

    for check_name, passed in checks.items():

        print(
            check_name + ":",
            "PASS" if passed else "FAIL"
        )

        if not passed:
            overall_pass = False

    test_passed = all(checks.values())

    print(
        "TEST RESULT:",
        "PASS" if test_passed else "FAIL"
    )


print("\n========== FINAL RESULT ==========")

print(
    "OVERALL RESULT:",
    "PASS" if overall_pass else "FAIL"
)
