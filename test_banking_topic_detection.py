
import pytest

from agent.fintech_agent import detect_banking_topic


@pytest.mark.parametrize(
    "question, expected",
    [
        (
            "What is a savings account?",
            "savings_account"
        ),
        (
            "What is a fixed deposit?",
            "fixed_deposit"
        ),
        (
            "What is a current account?",
            "current_account"
        ),
        (
            "Difference between savings account and fixed deposit",
            "savings_account_vs_fixed_deposit"
        ),
        (
            "How is a fixed deposit different from a savings account?",
            "savings_account_vs_fixed_deposit"
        ),
        (
            "Compare debit card vs credit card",
            "debit_card_vs_credit_card"
        )
    ]
)
def test_banking_topic_detection(question, expected):
    actual = detect_banking_topic(question)

    assert actual == expected
