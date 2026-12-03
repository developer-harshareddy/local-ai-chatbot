

from agent.intent_detector import detect_financial_intent


test_cases = [
    {
        "question": "Get account details",
        "expected": None
    },
    {
        "question": "Check transaction status",
        "expected": None
    },
    {
        "question": "Get account details for ACC9999",
        "expected": "account_summary"
    },
    {
        "question": "Check transaction status of TXN9999",
        "expected": "transaction_status"
    },
    {
        "question": "What is a savings account?",
        "expected": None
    },
    {
        "question": "GET ACCOUNT DETAILS FOR acc1001",
        "expected": "account_summary"
    },
    {
        "question": "Track transaction txn1002",
        "expected": "transaction_status"
    },
    {
        "question": "Tell me about banking services",
        "expected": None
    }
]


print("\n========== FINANCIAL INTENT REGRESSION TESTS ==========")

passed = 0

for index, test in enumerate(test_cases, start=1):

    question = test["question"]
    expected = test["expected"]

    result = detect_financial_intent(question)

    actual = (
        result["intent"]
        if result is not None
        else None
    )

    print(f"\nTEST CASE {index}")
    print("Question:", question)
    print("Expected:", expected)
    print("Actual:", actual)

    if actual == expected:
        print("RESULT: PASS")
        passed += 1
    else:
        print("RESULT: FAIL")


print("\n========== TEST SUMMARY ==========")
print(f"Passed: {passed}/{len(test_cases)}")
print(f"Failed: {len(test_cases) - passed}/{len(test_cases)}")
