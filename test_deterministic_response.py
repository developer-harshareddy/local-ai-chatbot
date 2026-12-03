

import unittest

from fintech_tools import (
    MOCK_ACCOUNTS,
    MOCK_TRANSACTIONS,
    get_recent_transactions
)

from deterministic_response import (
    format_money,
    format_account_summary,
    format_transaction,
    format_recent_transactions,
    build_financial_response
)


class TestDeterministicResponse(unittest.TestCase):

    def test_format_money(self):
        self.assertEqual(
            format_money("45000.00", "INR"),
            "₹45,000.00"
        )

    def test_format_account_summary(self):
        response = format_account_summary(
            MOCK_ACCOUNTS["ACC1001"]
        )

        self.assertIn("ACC1001", response)
        self.assertIn("SAVINGS", response)
        self.assertIn("₹45,000.00", response)

    def test_format_transaction(self):
        response = format_transaction(
            MOCK_TRANSACTIONS["TXN1001"]
        )

        self.assertIn("TXN1001", response)
        self.assertIn("SUCCESS", response)
        self.assertIn("₹1,500.00", response)

    def test_format_recent_transactions(self):
        transactions = get_recent_transactions("ACC1001")

        response = format_recent_transactions(transactions)

        self.assertEqual(response.count("TXN1001"), 1)
        self.assertEqual(response.count("TXN1002"), 1)
        self.assertEqual(response.count("TXN1003"), 0)

    def test_empty_recent_transactions(self):
        response = format_recent_transactions([])

        self.assertIn("No transactions were found", response)

    def test_build_response_from_execution_records(self):
        records = [
            {
                "tool_name": "get_account_summary",
                "status": "success",
                "result": MOCK_ACCOUNTS["ACC1001"]
            },
            {
                "tool_name": "get_recent_transactions",
                "status": "success",
                "result": get_recent_transactions("ACC1001")
            }
        ]

        response = build_financial_response(records)

        self.assertIsNotNone(response)
        self.assertIn("ACC1001", response)
        self.assertIn("₹45,000.00", response)

        self.assertEqual(response.count("TXN1001"), 1)
        self.assertEqual(response.count("TXN1002"), 1)

    def test_failed_tool_returns_safe_message(self):
        records = [
            {
                "tool_name": "get_account_summary",
                "status": "failed",
                "result": {"error": "Invalid data"}
            }
        ]

        response = build_financial_response(records)

        self.assertIsNotNone(response)
    
        self.assertIn("ACCOUNT LOOKUP", response)
    
        self.assertIn(
            "operation failed validation or execution",
            response
        )
    
        # Internal error details must not be exposed.
        self.assertNotIn("Invalid data", response)


if __name__ == "__main__":
    unittest.main(verbosity=2)
