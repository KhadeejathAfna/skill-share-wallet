import unittest
from src.models.user import User
from src.models.transaction import Transaction
from src.models.credit_history import CreditHistory
from src.models.uploaded_data import UploadedData

class TestModels(unittest.TestCase):

    def setUp(self):
        self.user = User(username="testuser", email="test@example.com", password="securepassword")
        self.transaction = Transaction(transaction_id="txn123", user_id="user123", amount=100.0, timestamp="2023-10-01T12:00:00Z")
        self.credit_history = CreditHistory(user_id="user123", credit_score=750, history_records=[])
        self.uploaded_data = UploadedData(user_id="user123", file_name="document.pdf", upload_date="2023-10-01T12:00:00Z")

    def test_user_creation(self):
        self.assertEqual(self.user.username, "testuser")
        self.assertEqual(self.user.email, "test@example.com")

    def test_transaction_creation(self):
        self.assertEqual(self.transaction.transaction_id, "txn123")
        self.assertEqual(self.transaction.amount, 100.0)

    def test_credit_history_creation(self):
        self.assertEqual(self.credit_history.user_id, "user123")
        self.assertEqual(self.credit_history.credit_score, 750)

    def test_uploaded_data_creation(self):
        self.assertEqual(self.uploaded_data.file_name, "document.pdf")
        self.assertEqual(self.uploaded_data.user_id, "user123")

if __name__ == '__main__':
    unittest.main()