
import pytest

from agent.intent_detector import detect_financial_intent


test_cases = [
    (
        "Get account details for ACC1001",
        "account_summary",
        "get_account_summary"
    ),
    (
        "Show recent transactions for ACC1001",
        "recent_transactions",
        "get_recent_transactions"
    ),
    (
        "Check transaction status of TXN1002",
        "transaction_status",
        "get_transaction_status"
    ),
    (
        "Track transaction TXN1002",
        "transaction_status",
        "get_transaction_status"
    ),
    (
        "What is a savings account?",
        None,
        None
    ),
    (
        "Tell me something about banking",
        None,
        None
    )
]


@pytest.mark.parametrize(
    "question, expected_intent, expected_tool",
    test_cases
)
def test_financial_intent_detection(
    question,
    expected_intent,
    expected_tool
):
    result = detect_financial_intent(question)

    actual_intent = result["intent"] if result else None
    actual_tool = result["tool_name"] if result else None

    assert actual_intent == expected_intent
    assert actual_tool == expected_tool
