import re


def detect_financial_intent(question):

    if not isinstance(question, str) or not question.strip():
        return None

    question = question.lower()

    account_match = re.search(
        r"\bACC\d+\b", question, re.IGNORECASE
    )
    transaction_match = re.search(
        r"\bTXN\d+\b", question, re.IGNORECASE
    )

    transaction_status_patterns = [
        r"\btransaction status\b",
        r"\bstatus of (?:the )?transaction\b",
        r"\bcheck (?:the )?transaction\b",
        r"\btrack (?:the )?transaction\b"
    ]

    if (
        transaction_match
        and any(re.search(p, question) for p in transaction_status_patterns)
    ):
        return {
            "intent": "transaction_status",
            "tool_name": "get_transaction_status",
            "arguments": {
                "transaction_id": transaction_match.group(0).upper()
            }
        }

    recent_transaction_patterns = [
        r"\brecent transactions\b",
        r"\btransaction history\b",
        r"\bshow transactions\b",
        r"\blist transactions\b",
        r"\btransaction details\b"
    ]

    if (
        account_match
        and any(re.search(p, question) for p in recent_transaction_patterns)
    ):
        return {
            "intent": "recent_transactions",
            "tool_name": "get_recent_transactions",
            "arguments": {
                "account_id": account_match.group(0).upper()
            }
        }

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
        r"\bshow balance\b",
        r"\baccount type\b",
        r"\btype of account\b"
    ]

    if (
        account_match
        and any(re.search(p, question) for p in account_summary_patterns)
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

    account_match = re.search(
        r"\bACC\d+\b", question, re.IGNORECASE
    )
    transaction_match = re.search(
        r"\bTXN\d+\b", question, re.IGNORECASE
    )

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
        r"\bshow balance\b",
        r"\baccount type\b",
        r"\btype of account\b"
    ]

    recent_transaction_patterns = [
        r"\brecent transactions\b",
        r"\btransaction history\b",
        r"\bshow transactions\b",
        r"\blist transactions\b",
        r"\btransaction details\b"
    ]

    transaction_status_patterns = [
        r"\btransaction status\b",
        r"\bstatus of (?:the )?transaction\b",
        r"\bcheck (?:the )?transaction\b",
        r"\btrack (?:the )?transaction\b"
    ]

    has_account_summary_intent = any(
        re.search(pattern, question, re.IGNORECASE)
        for pattern in account_summary_patterns
    )

    has_recent_transactions_intent = any(
        re.search(pattern, question, re.IGNORECASE)
        for pattern in recent_transaction_patterns
    )

    has_transaction_status_intent = any(
        re.search(pattern, question, re.IGNORECASE)
        for pattern in transaction_status_patterns
    )

    if has_account_summary_intent:
        if account_match:
            intents.append({
                "intent": "account_summary",
                "tool_name": "get_account_summary",
                "arguments": {
                    "account_id": account_match.group(0).upper()
                }
            })
        else:
            intents.append({
                "intent": "missing_identifier",
                "required_identifier": "account"
            })

    if has_recent_transactions_intent:
        if account_match:
            intents.append({
                "intent": "recent_transactions",
                "tool_name": "get_recent_transactions",
                "arguments": {
                    "account_id": account_match.group(0).upper()
                }
            })
        else:
            intents.append({
                "intent": "missing_identifier",
                "required_identifier": "account"
            })

    if has_transaction_status_intent:
        if transaction_match:
            intents.append({
                "intent": "transaction_status",
                "tool_name": "get_transaction_status",
                "arguments": {
                    "transaction_id": transaction_match.group(0).upper()
                }
            })
        else:
            intents.append({
                "intent": "missing_identifier",
                "required_identifier": "transaction"
            })

    return intents
