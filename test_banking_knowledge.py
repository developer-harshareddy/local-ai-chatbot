
from rag_service import RAGService


def test_banking_knowledge():

    print("\n========== BANKING KNOWLEDGE RETRIEVAL TEST ==========")

    rag_service = RAGService(
        collection_name="banking_knowledge"
    )

    test_cases = [
        {
            "question": "What is a savings account?",
            "expected_topic": "savings_account"
        },
        {
            "question": "How is a fixed deposit different from a savings account?",
            "expected_topic": "savings_account_vs_fixed_deposit"
        },
        {
            "question": "What is the difference between a debit card and a credit card?",
            "expected_topic": "debit_card_vs_credit_card"
        }
    ]

    passed = 0

    for test_case in test_cases:

        question = test_case["question"]
        expected_topic = test_case["expected_topic"]

        print("\nQUESTION:", question)

        results = rag_service.retrieve_context(
            question,
            top_k=2
        )

        if not results:
            print("FAIL: No knowledge retrieved.")
            continue

        best_result = results[0]

        actual_topic = best_result["metadata"].get("topic")

        print("Expected topic:", expected_topic)
        print("Retrieved topic:", actual_topic)
        print("Distance:", best_result["distance"])
        print("Source:", best_result["metadata"].get("source"))

        if actual_topic == expected_topic:
            print("PASS: Correct topic retrieved.")
            passed += 1
        else:
            print("FAIL: Incorrect topic retrieved.")

        print("\nRetrieved content:")
        print(best_result["text"][:400])

    print("\n========== TEST SUMMARY ==========")
    print(f"Passed: {passed}/{len(test_cases)}")

    if passed != len(test_cases):
        raise AssertionError(
            "Some banking knowledge retrieval tests failed."
        )


if __name__ == "__main__":
    test_banking_knowledge()
