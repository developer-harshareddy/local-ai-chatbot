
from agent.agent_runner import run_fintech_agent


def test_savings_account_answer():

    question = "What is a savings account?"

    result = run_fintech_agent(question)
    answer = result["answer"].lower()

    print("\n========== BANKING ANSWER GROUNDING TEST ==========")
    print("Question:", question)
    print("Answer:", result["answer"])

    # Concepts explicitly supported by banking_basics.txt.
    required_phrases = [
        "individuals",
        "deposit",
        "withdraw",
        "interest"
    ]

    for phrase in required_phrases:
        assert phrase in answer, (
            f"Missing supported concept: {phrase}"
        )

    # Known unsupported claims and variations.
    unsupported_phrases = [
        "checking accounts",
        "emergency funds",
        "long-term financial goals",
        "without incurring fees",
        "online banking portals",
        "higher interest rates",
        "lower interest rates",
        "more readily available",
        "keep their funds safely",
        "more secure way"
    ]

    detected_claims = [
        phrase for phrase in unsupported_phrases
        if phrase in answer
    ]

    assert not detected_claims, (
        "Unsupported claims detected: "
        + ", ".join(detected_claims)
    )

    print("\nPASS: Savings account answer passed grounding checks.")


if __name__ == "__main__":
    test_savings_account_answer()
