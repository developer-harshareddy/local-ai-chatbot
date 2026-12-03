
import pytest

from agent.intent_detector import detect_financial_intents


def test_detects_account_and_recent_transaction_intents():
    question = (
        "Get account details and show recent "
        "transactions for ACC1001"
    )

    intents = detect_financial_intents(question)

    expected_tools = {
        "get_account_summary",
        "get_recent_transactions"
    }

    actual_tools = {
        intent["tool_name"]
        for intent in intents
    }

    assert actual_tools == expected_tools
    assert len(intents) == 2


def test_detects_multiple_intents_with_same_account_id():
    question = (
        "Get account details and show recent transactions "
        "for ACC1001"
    )

    intents = detect_financial_intents(question)

    for intent in intents:
        assert intent["arguments"]["account_id"] == "ACC1001"


def test_single_financial_request_returns_one_intent():
    intents = detect_financial_intents(
        "Get account details for ACC1001"
    )

    assert len(intents) == 1
    assert intents[0]["tool_name"] == "get_account_summary"


def test_general_banking_question_returns_no_financial_intents():
    intents = detect_financial_intents(
        "What is a savings account?"
    )

    assert intents == []
