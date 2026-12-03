

from decimal import Decimal


def format_money(amount, currency):
    """Format a validated financial amount."""

    formatted_amount = f"{Decimal(str(amount)):,.2f}"

    currency_symbols = {
        "INR": "\u20b9",
        "USD": "$",
        "EUR": "\u20ac",
        "GBP": "\u00a3"
    }

    symbol = currency_symbols.get(currency, f"{currency} ")

    return f"{symbol}{formatted_amount}"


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

    Also report failed financial tool executions without
    exposing unvalidated financial data.
    """

    if not isinstance(execution_records, list):
        return None

    response_sections = []

    for record in execution_records:

        if not isinstance(record, dict):
            continue

        tool_name = record.get("tool_name")
        result = record.get("result")
        status = record.get("status")

        # Process successful tool executions.
        if status == "success":

            if tool_name == "get_account_summary":

                if not isinstance(result, dict):
                    continue

                response_sections.append(
                    "ACCOUNT DETAILS\n"
                    + format_account_summary(result)
                )

            elif tool_name == "get_transaction_status":

                if not isinstance(result, dict):
                    continue

                response_sections.append(
                    "TRANSACTION DETAILS\n"
                    + format_transaction(result)
                )

            elif tool_name == "get_recent_transactions":

                if not isinstance(result, list):
                    continue

                response_sections.append(
                    "RECENT TRANSACTIONS\n"
                    + format_recent_transactions(result)
                )

        # Report failed tool executions.
        elif status == "failed":

            arguments = record.get("arguments", {})

            if not isinstance(arguments, dict):
                arguments = {}

            error_message = ""

            if isinstance(result, dict):
                error_message = str(
                    result.get("error", "")
                ).lower()

            if "not found" in error_message:
                reason = "was not found in our records."
            else:
                reason = (
                    "could not be retrieved because "
                    "the operation failed validation or execution."
                )

            if tool_name == "get_account_summary":

                account_id = arguments.get(
                    "account_id", "the requested account"
                )

                response_sections.append(
                    "ACCOUNT LOOKUP\n"
                    f"Account {account_id} {reason}"
                )

            elif tool_name == "get_transaction_status":

                transaction_id = arguments.get(
                    "transaction_id",
                    "the requested transaction"
                )

                response_sections.append(
                    "TRANSACTION LOOKUP\n"
                    f"Transaction {transaction_id} {reason}"
                )

            elif tool_name == "get_recent_transactions":

                account_id = arguments.get(
                    "account_id", "the requested account"
                )

                response_sections.append(
                    "RECENT TRANSACTION LOOKUP\n"
                    f"Recent transactions for account "
                    f"{account_id} {reason}"
                )

    if not response_sections:
        return None

    return (
        "Here are the results of your financial requests:\n\n"
        + "\n\n".join(response_sections)
    )
