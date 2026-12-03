

from agent.intent_detector import detect_financial_intent


test_cases = [
    {
        "question": "Get account details for ACC1001",
        "expected_intent": "account_summary",
        "expected_tool": "get_account_summary"
    },
    {
        "question": "Show recent transactions for ACC1001",
        "expected_intent": "recent_transactions",
        "expected_tool": "get_recent_transactions"
    },
    {
        "question": "Check transaction status of TXN1002",
        "expected_intent": "transaction_status",
        "expected_tool": "get_transaction_status"
    },
    {
        "question": "Track transaction TXN1002",
        "expected_intent": "transaction_status",
        "expected_tool": "get_transaction_status"
    },
    {
        "question": "What is a savings account?",
        "expected_intent": None,
        "expected_tool": None
    },
    {
        "question": "Tell me something about banking",
        "expected_intent": None,
        "expected_tool": None
    }
]


print("\n========== FINANCIAL INTENT DETECTOR TESTS ==========")

passed = 0

for index, test in enumerate(test_cases, start=1):

    result = detect_financial_intent(test["question"])

    actual_intent = (
        result["intent"] if result else None
    )

    actual_tool = (
        result["tool_name"] if result else None
    )

    success = (
        actual_intent == test["expected_intent"]
        and actual_tool == test["expected_tool"]
    )

    print(f"\nTEST CASE {index}")
    print("Question:", test["question"])
    print("Expected intent:", test["expected_intent"])
    print("Actual intent:", actual_intent)
    print("Expected tool:", test["expected_tool"])
    print("Actual tool:", actual_tool)
    print("Result:", "PASS" if success else "FAIL")

    if success:
        passed += 1

print(
    f"\nRESULT: {passed}/{len(test_cases)} tests passed."
)

if passed != len(test_cases):
    raise AssertionError(
        "Some financial intent detection tests failed."
    )
