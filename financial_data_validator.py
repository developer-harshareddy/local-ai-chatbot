

from decimal import Decimal, InvalidOperation
import re


# --------------------------------------------------
# VALIDATION CONSTANTS
# --------------------------------------------------

VALID_ACCOUNT_TYPES = {
    "SAVINGS",
    "CURRENT"
}

VALID_ACCOUNT_STATUSES = {
    "ACTIVE",
    "INACTIVE",
    "CLOSED",
    "BLOCKED"
}

VALID_TRANSACTION_STATUSES = {
    "SUCCESS",
    "PENDING",
    "FAILED"
}

VALID_CURRENCIES = {
    "INR"
}

VALID_TRANSACTION_TYPES = {
    "UPI",
    "IMPS",
    "NEFT"
}


# --------------------------------------------------
# COMMON VALIDATION HELPERS
# --------------------------------------------------

def is_valid_identifier(value, pattern):

    return (
        isinstance(value, str)
        and re.fullmatch(pattern, value) is not None
    )


def is_valid_money(value):

    if not isinstance(value, (str, int, float, Decimal)):
        return False

    if isinstance(value, bool):
        return False

    try:
        amount = Decimal(str(value))

        return amount.is_finite() and amount >= 0

    except (InvalidOperation, ValueError):
        return False


def is_valid_currency(currency):

    return (
        isinstance(currency, str)
        and currency in VALID_CURRENCIES
    )


# --------------------------------------------------
# ACCOUNT VALIDATION
# --------------------------------------------------

def validate_account_summary(data):

    if not isinstance(data, dict):
        return False

    required_fields = {
        "account_id",
        "customer_id",
        "account_type",
        "currency",
        "available_balance",
        "account_status"
    }

    if not required_fields.issubset(data.keys()):
        return False

    if not is_valid_identifier(
        data["account_id"],
        r"ACC\d+"
    ):
        return False

    if not is_valid_identifier(
        data["customer_id"],
        r"CUST\d+"
    ):
        return False

    if data["account_type"] not in VALID_ACCOUNT_TYPES:
        return False

    if not is_valid_currency(data["currency"]):
        return False

    if not is_valid_money(data["available_balance"]):
        return False

    if data["account_status"] not in VALID_ACCOUNT_STATUSES:
        return False

    return True


# --------------------------------------------------
# TRANSACTION VALIDATION
# --------------------------------------------------

def validate_transaction(data):

    if not isinstance(data, dict):
        return False

    required_fields = {
        "transaction_id",
        "account_id",
        "amount",
        "currency",
        "transaction_type",
        "status",
        "description"
    }

    if not required_fields.issubset(data.keys()):
        return False

    if not is_valid_identifier(
        data["transaction_id"],
        r"TXN\d+"
    ):
        return False

    if not is_valid_identifier(
        data["account_id"],
        r"ACC\d+"
    ):
        return False

    if not is_valid_money(data["amount"]):
        return False

    if not is_valid_currency(data["currency"]):
        return False

    if data["transaction_type"] not in VALID_TRANSACTION_TYPES:
        return False

    if data["status"] not in VALID_TRANSACTION_STATUSES:
        return False

    if not isinstance(data["description"], str):
        return False

    if not data["description"].strip():
        return False

    return True


# --------------------------------------------------
# RECENT TRANSACTIONS VALIDATION
# --------------------------------------------------

def validate_recent_transactions(data):

    if not isinstance(data, list):
        return False

    return all(
        validate_transaction(transaction)
        for transaction in data
    )
