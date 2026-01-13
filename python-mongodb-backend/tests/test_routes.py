import unittest
from src.main import app

class TestRoutes(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_user_creation(self):
        response = self.app.post('/users', json={
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'securepassword'
        })
        self.assertEqual(response.status_code, 201)
        self.assertIn('user_id', response.get_json())

    def test_get_user(self):
        response = self.app.get('/users/testuser')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()['username'], 'testuser')

    def test_transaction_creation(self):
        response = self.app.post('/transactions', json={
            'user_id': 'testuser',
            'amount': 100.0
        })
        self.assertEqual(response.status_code, 201)
        self.assertIn('transaction_id', response.get_json())

    def test_get_credit_history(self):
        response = self.app.get('/credit/testuser')
        self.assertEqual(response.status_code, 200)
        self.assertIn('credit_score', response.get_json())

    def test_upload_data(self):
        response = self.app.post('/data/upload', data={
            'file': (BytesIO(b'test data'), 'testfile.txt'),
            'user_id': 'testuser'
        })
        self.assertEqual(response.status_code, 201)
        self.assertIn('file_id', response.get_json())

if __name__ == '__main__':
    unittest.main()