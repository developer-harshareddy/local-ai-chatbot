

import unittest
from copy import deepcopy

from fintech_tools import (
    MOCK_ACCOUNTS,
    MOCK_TRANSACTIONS,
    get_recent_transactions
)

from financial_data_validator import (
    validate_account_summary,
    validate_transaction,
    validate_recent_transactions
)


class TestFinancialDataValidator(unittest.TestCase):

    def test_valid_account_summary(self):
        account = MOCK_ACCOUNTS["ACC1001"]
        self.assertTrue(validate_account_summary(account))

    def test_valid_transaction(self):
        transaction = MOCK_TRANSACTIONS["TXN1001"]
        self.assertTrue(validate_transaction(transaction))

    def test_valid_recent_transactions(self):
        transactions = get_recent_transactions("ACC1001")
        self.assertTrue(validate_recent_transactions(transactions))

    def test_account_missing_required_field(self):
        account = deepcopy(MOCK_ACCOUNTS["ACC1001"])
        del account["available_balance"]

        self.assertFalse(validate_account_summary(account))

    def test_invalid_account_id(self):
        account = deepcopy(MOCK_ACCOUNTS["ACC1001"])
        account["account_id"] = "INVALID1001"

        self.assertFalse(validate_account_summary(account))

    def test_invalid_account_type(self):
        account = deepcopy(MOCK_ACCOUNTS["ACC1001"])
        account["account_type"] = "UNKNOWN"

        self.assertFalse(validate_account_summary(account))

    def test_negative_account_balance(self):
        account = deepcopy(MOCK_ACCOUNTS["ACC1001"])
        account["available_balance"] = "-500.00"

        self.assertFalse(validate_account_summary(account))

    def test_invalid_account_currency(self):
        account = deepcopy(MOCK_ACCOUNTS["ACC1001"])
        account["currency"] = "USD"

        self.assertFalse(validate_account_summary(account))

    def test_transaction_missing_field(self):
        transaction = deepcopy(MOCK_TRANSACTIONS["TXN1001"])
        del transaction["status"]

        self.assertFalse(validate_transaction(transaction))

    def test_invalid_transaction_id(self):
        transaction = deepcopy(MOCK_TRANSACTIONS["TXN1001"])
        transaction["transaction_id"] = "INVALID1001"

        self.assertFalse(validate_transaction(transaction))

    def test_invalid_transaction_status(self):
        transaction = deepcopy(MOCK_TRANSACTIONS["TXN1001"])
        transaction["status"] = "UNKNOWN"

        self.assertFalse(validate_transaction(transaction))

    def test_negative_transaction_amount(self):
        transaction = deepcopy(MOCK_TRANSACTIONS["TXN1001"])
        transaction["amount"] = "-1500.00"

        self.assertFalse(validate_transaction(transaction))

    def test_invalid_transaction_amount(self):
        transaction = deepcopy(MOCK_TRANSACTIONS["TXN1001"])
        transaction["amount"] = "NOT_A_NUMBER"

        self.assertFalse(validate_transaction(transaction))

    def test_empty_transaction_description(self):
        transaction = deepcopy(MOCK_TRANSACTIONS["TXN1001"])
        transaction["description"] = "   "

        self.assertFalse(validate_transaction(transaction))

    def test_recent_transactions_with_invalid_record(self):
        transactions = get_recent_transactions("ACC1001")
        transactions.append({"transaction_id": "INVALID"})

        self.assertFalse(validate_recent_transactions(transactions))

    def test_recent_transactions_wrong_data_type(self):
        self.assertFalse(validate_recent_transactions("not a list"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
