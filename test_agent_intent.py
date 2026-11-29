

from agent.agent_runner import run_fintech_agent


test_cases = [
    {
        "question": "What is a savings account?",
        "expected_tool_calls": 0
    },
    {
        "question": "Get account details for ACC1001",
        "expected_tool_calls": 1
    },
    {
        "question": "Show recent transactions for ACC1001",
        "expected_tool_calls": 1
    },
    {
        "question": "Check transaction status of TXN1002",
        "expected_tool_calls": 1
    }
]

print("\n========== AGENT INTENT TESTS ==========")

for index, test in enumerate(test_cases, start=1):

    print(f"\nTEST CASE {index}")
    print("Question:", test["question"])

    result = run_fintech_agent(test["question"])

    actual_tool_calls = result["tool_calls_count"]

    print("Expected tool calls:", test["expected_tool_calls"])
    print("Actual tool calls:", actual_tool_calls)
    print("Workflow status:", result["workflow_status"])
    print("Agent response:", result["answer"])

    if actual_tool_calls == test["expected_tool_calls"]:
        print("RESULT: PASS")
    else:
        print("RESULT: FAIL")
