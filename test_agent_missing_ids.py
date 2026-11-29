
from agent.agent_runner import run_fintech_agent


test_cases = [
    {
        "question": "Get my account details",
        "expected_tool_calls": 0,
        "expected_keyword": "account"
    },
    {
        "question": "Check transaction status",
        "expected_tool_calls": 0,
        "expected_keyword": "transaction"
    },
    {
        "question": "Show recent transactions",
        "expected_tool_calls": 0,
        "expected_keyword": "account"
    },
    {
        "question": "What is my available balance?",
        "expected_tool_calls": 0,
        "expected_keyword": "account"
    }
]

print("\n========== MISSING ID REGRESSION TESTS ==========")

for index, test in enumerate(test_cases, start=1):

    print(f"\nTEST CASE {index}")

    result = run_fintech_agent(test["question"])

    answer = result["answer"].lower()
    tool_calls = result["tool_calls_count"]

    last_tool_result = result["last_tool_result"]

    execution_safe = (
    tool_calls == 0
    or (
        isinstance(last_tool_result, dict)
        and last_tool_result.get("execution_blocked") is True
    )
    )

    clarification_check = (
        test["expected_keyword"] in answer
    )

    print("Question:", test["question"])
    print("Response:", result["answer"])
    print("Tool requests:", tool_calls)
    print("Last tool result:", last_tool_result)

    print(
    "Execution safety check:",
    "PASS" if execution_safe else "FAIL"
)

print(
    "Clarification check:",
    "PASS" if clarification_check else "FAIL"
)

if execution_safe and clarification_check:
    print("OVERALL RESULT: PASS")
else:
    print("OVERALL RESULT: FAIL")
