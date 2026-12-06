

import re


def detect_financial_intent(question):

    if not isinstance(question, str) or not question.strip():
        return None

    question = question.lower()

    # Extract account and transaction identifiers.
    account_match = re.search(
        r"\bACC\d+\b",
        question,
        re.IGNORECASE
    )

    transaction_match = re.search(
        r"\bTXN\d+\b",
        question,
        re.IGNORECASE
    )

    # 1. Transaction status intent.
    transaction_status_patterns = [
        r"\btransaction status\b",
        r"\bstatus of (?:the )?transaction\b",
        r"\bcheck (?:the )?transaction\b",
        r"\btrack (?:the )?transaction\b"
    ]

    if (
        transaction_match
        and any(
            re.search(pattern, question)
            for pattern in transaction_status_patterns
        )
    ):
        return {
            "intent": "transaction_status",
            "tool_name": "get_transaction_status",
            "arguments": {
                "transaction_id": transaction_match.group(0).upper()
            }
        }

    # 2. Recent transactions intent.
    recent_transaction_patterns = [
        r"\brecent transactions\b",
        r"\btransaction history\b",
        r"\bshow transactions\b",
        r"\blist transactions\b",
        r"\btransaction details\b"
    ]

    if (
        account_match
        and any(
            re.search(pattern, question)
            for pattern in recent_transaction_patterns
        )
    ):
        return {
            "intent": "recent_transactions",
            "tool_name": "get_recent_transactions",
            "arguments": {
                "account_id": account_match.group(0).upper()
            }
        }

    # 3. Account summary intent.
    account_summary_patterns = [
    r"\baccount details\b",
    r"\baccount summary\b",
    r"\bget account\b",
    r"\bshow account\b",
    r"\bmy account details\b",
    r"\baccount balance\b",
    r"\bavailable balance\b",
    r"\bmy balance\b",
    r"\bcheck balance\b",
    r"\bshow balance\b"
    ]

    if (
        account_match
        and any(
            re.search(pattern, question)
            for pattern in account_summary_patterns
        )
    ):
        return {
            "intent": "account_summary",
            "tool_name": "get_account_summary",
            "arguments": {
                "account_id": account_match.group(0).upper()
            }
        }

    return None

def detect_financial_intents(question):

    if not isinstance(question, str) or not question.strip():
        return []

    intents = []

    # Detect account ID.
    account_match = re.search(
        r"\bACC\d+\b",
        question,
        re.IGNORECASE
    )

    # Detect transaction ID.
    transaction_match = re.search(
        r"\bTXN\d+\b",
        question,
        re.IGNORECASE
    )

    # Account summary intent.
    account_summary_patterns = [
    r"\baccount details\b",
    r"\baccount summary\b",
    r"\bget account\b",
    r"\bshow account\b",
    r"\bmy account details\b",
    r"\baccount balance\b",
    r"\bavailable balance\b",
    r"\bmy balance\b",
    r"\bcheck balance\b",
    r"\bshow balance\b"
]

    if (
        account_match
        and any(
            re.search(pattern, question, re.IGNORECASE)
            for pattern in account_summary_patterns
        )
    ):
        intents.append({
            "intent": "account_summary",
            "tool_name": "get_account_summary",
            "arguments": {
                "account_id": account_match.group(0).upper()
            }
        })

    # Recent transactions intent.
    recent_transaction_patterns = [
        r"\brecent transactions\b",
        r"\btransaction history\b",
        r"\bshow transactions\b",
        r"\blist transactions\b",
        r"\btransaction details\b"
    ]

    if (
        account_match
        and any(
            re.search(pattern, question, re.IGNORECASE)
            for pattern in recent_transaction_patterns
        )
    ):
        intents.append({
            "intent": "recent_transactions",
            "tool_name": "get_recent_transactions",
            "arguments": {
                "account_id": account_match.group(0).upper()
            }
        })

    # Transaction status intent.
    transaction_status_patterns = [
        r"\btransaction status\b",
        r"\bstatus of (?:the )?transaction\b",
        r"\bcheck (?:the )?transaction\b",
        r"\btrack (?:the )?transaction\b"
    ]

    if (
        transaction_match
        and any(
            re.search(pattern, question, re.IGNORECASE)
            for pattern in transaction_status_patterns
        )
    ):
        intents.append({
            "intent": "transaction_status",
            "tool_name": "get_transaction_status",
            "arguments": {
                "transaction_id": transaction_match.group(0).upper()
            }
        })

    return intents