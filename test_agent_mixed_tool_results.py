
from agent.agent_runner import run_fintech_agent


question = (
    "Get account details for ACC1001 and "
    "check transaction status of TXN9999"
)

print("\n========== MIXED TOOL RESULT TEST ==========")

result = run_fintech_agent(question)

records = result.get("tool_execution_results", [])

print("\nFINAL RESPONSE:")
print(result["answer"])

print("\nTOOL EXECUTION RECORDS:")

for record in records:
    print("\nTool:", record["tool_name"])
    print("Arguments:", record["arguments"])
    print("Status:", record["status"])
    print("Result:", record["result"])


# Validate individual tool executions.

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

checks = {
    "Two tool executions": len(records) == 2,

    "Account execution successful": (
        account_record is not None
        and account_record["status"] == "success"
    ),

    "Transaction execution failed": (
        transaction_record is not None
        and transaction_record["status"] == "failed"
    ),

    "Correct account data": (
        account_record is not None
        and account_record["result"]["available_balance"]
        == "45000.00"
    ),

    "Unknown transaction rejected": (
        transaction_record is not None
        and "not found" in str(
            transaction_record["result"]
        ).lower()
    )
}

print("\n========== VALIDATION ==========")

for name, passed in checks.items():
    print(
        name + ":",
        "PASS" if passed else "FAIL"
    )

print("\nOVERALL RESULT:", (
    "PASS" if all(checks.values()) else "FAIL"
))