

from decimal import Decimal


def format_money(amount, currency):
    """Format a validated financial amount."""

    formatted_amount = f"{Decimal(str(amount)):,.2f}"

    if currency == "INR":
        return f"₹{formatted_amount}"

    return f"\u20b9{formatted_amount}"


def format_account_summary(data):
    """Build an account summary from validated data."""

    lines = [
        f"Account ID: {data['account_id']}",
        f"Customer ID: {data['customer_id']}",
        f"Account Type: {data['account_type']}",
        (
            "Available Balance: "
            + format_money(
                data["available_balance"],
                data["currency"]
            )
        ),
        f"Account Status: {data['account_status']}"
    ]

    return "\n".join(lines)


def format_transaction(data):
    """Build a transaction summary from validated data."""

    lines = [
        f"Transaction ID: {data['transaction_id']}",
        f"Account ID: {data['account_id']}",
        (
            "Amount: "
            + format_money(data["amount"], data["currency"])
        ),
        f"Transaction Type: {data['transaction_type']}",
        f"Status: {data['status']}",
        f"Description: {data['description']}"
    ]

    return "\n".join(lines)


def format_recent_transactions(transactions):
    """Build a transaction list from validated records."""

    if not transactions:
        return "No transactions were found for this account."

    lines = []

    for index, transaction in enumerate(transactions, start=1):

        lines.append(
            f"{index}. {transaction['transaction_id']} - "
            f"{format_money(transaction['amount'], transaction['currency'])}"
        )

        lines.append(
            f"   Type: {transaction['transaction_type']}"
        )

        lines.append(
            f"   Status: {transaction['status']}"
        )

        lines.append(
            f"   Description: {transaction['description']}"
        )

    return "\n".join(lines)


def build_financial_response(execution_records):
    """
    Build a deterministic response using successful,
    validated financial tool execution records.

    Return None when no successful supported financial
    tool execution is available.
    """

    if not isinstance(execution_records, list):
        return None

    response_sections = []

    for record in execution_records:

        if not isinstance(record, dict):
            continue

        if record.get("status") != "success":
            continue

        tool_name = record.get("tool_name")
        result = record.get("result")

        if tool_name == "get_account_summary":

            response_sections.append(
                "ACCOUNT DETAILS\n"
                + format_account_summary(result)
            )

        elif tool_name == "get_transaction_status":

            response_sections.append(
                "TRANSACTION DETAILS\n"
                + format_transaction(result)
            )

        elif tool_name == "get_recent_transactions":

            response_sections.append(
                "RECENT TRANSACTIONS\n"
                + format_recent_transactions(result)
            )

    if not response_sections:
        return None

    return (
        "Here are the details retrieved from your account records:\n\n"
        + "\n\n".join(response_sections)
    )
