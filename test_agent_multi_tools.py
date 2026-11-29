
from agent.agent_runner import run_fintech_agent


question = (
    "Get account details and show recent "
    "transactions for ACC1001"
)

print("\n========== MULTI-TOOL EXECUTION TEST ==========")

result = run_fintech_agent(question)

print("\nFINAL RESPONSE:")
print(result["answer"])

print("\nWORKFLOW DETAILS:")
print("Tool requests:", result["tool_calls_count"])
print("Workflow status:", result["workflow_status"])

execution_results = result["tool_execution_results"]

print("\n========== TOOL EXECUTION RECORDS ==========")

for index, record in enumerate(execution_results, start=1):

    print(f"\nTOOL EXECUTION {index}")

    print("Tool name:", record["tool_name"])
    print("Arguments:", record["arguments"])
    print("Status:", record["status"])
    print("Result:", record["result"])


# Validation
expected_tools = {
    "get_account_summary",
    "get_recent_transactions"
}

actual_tools = {
    record["tool_name"]
    for record in execution_results
}

all_successful = all(
    record["status"] == "success"
    for record in execution_results
)

correct_account_ids = all(
    record["arguments"].get("account_id") == "ACC1001"
    for record in execution_results
)

print("\n========== VALIDATION ==========")

print(
    "TOOL COUNT CHECK:",
    "PASS" if len(execution_results) == 2 else "FAIL"
)

print(
    "EXPECTED TOOLS CHECK:",
    "PASS" if actual_tools == expected_tools else "FAIL"
)

print(
    "EXECUTION STATUS CHECK:",
    "PASS" if all_successful else "FAIL"
)

print(
    "ACCOUNT ID VALIDATION:",
    "PASS" if correct_account_ids else "FAIL"
)

print(
    "WORKFLOW CHECK:",
    "PASS" if result["workflow_status"] == "completed" else "FAIL"
)
