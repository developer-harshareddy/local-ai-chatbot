
import pytest

from agent.intent_detector import detect_financial_intent


test_cases = [
    ("Get account details", None),
    ("Check transaction status", None),
    ("Get account details for ACC9999", "account_summary"),
    ("Check transaction status of TXN9999", "transaction_status"),
    ("What is a savings account?", None),
    ("GET ACCOUNT DETAILS FOR acc1001", "account_summary"),
    ("Track transaction txn1002", "transaction_status"),
    ("Tell me about banking services", None),
    ("Show my account balance for ACC1001", "account_summary"),
    ("What is the available balance in ACC1001?", "account_summary"),
    ("Check balance for ACC1001", "account_summary"),
    ("Show balance for ACC1001", "account_summary")
]


@pytest.mark.parametrize(
    "question, expected",
    test_cases
)
def test_financial_intent_regression(question, expected):
    result = detect_financial_intent(question)

    actual = result["intent"] if result is not None else None

    assert actual == expected
