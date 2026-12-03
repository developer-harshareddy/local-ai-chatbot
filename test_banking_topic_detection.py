

from agent.fintech_agent import detect_banking_topic


test_cases = [
    {
        "question": "What is a savings account?",
        "expected": "savings_account"
    },
    {
        "question": "What is a fixed deposit?",
        "expected": "fixed_deposit"
    },
    {
        "question": "What is a current account?",
        "expected": "current_account"
    },
    {
        "question": "Difference between savings account and fixed deposit",
        "expected": "savings_account_vs_fixed_deposit"
    },
    {
        "question": "How is a fixed deposit different from a savings account?",
        "expected": "savings_account_vs_fixed_deposit"
    },
    {
        "question": "Compare debit card vs credit card",
        "expected": "debit_card_vs_credit_card"
    }
]

print("\n========== BANKING TOPIC DETECTION TESTS ==========")

passed = 0

for index, test in enumerate(test_cases, start=1):

    actual = detect_banking_topic(test["question"])

    success = actual == test["expected"]

    print(f"\nTEST CASE {index}")
    print("Question:", test["question"])
    print("Expected:", test["expected"])
    print("Actual:", actual)
    print("Result:", "PASS" if success else "FAIL")

    if success:
        passed += 1

print(f"\nRESULT: {passed}/{len(test_cases)} tests passed.")

if passed != len(test_cases):
    raise AssertionError("Some banking topic detection tests failed.")
