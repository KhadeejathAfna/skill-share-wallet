"""
DatabaseQueries
----------------
Compatibility layer for legacy-style DB operations.

IMPORTANT:
- Uses MongoEngine ONLY
- No PyMongo
- No ObjectId
- Works cleanly with Clerk webhook + models
"""

from src.models.user import User
from src.models.transaction import Transaction
from src.models.credit_history import CreditHistory
from src.models.uploaded_data import UploadedData


class DatabaseQueries:

    # ---------- USERS ----------

    def create_user(self, clerk_id, email, name=None):
        """
        Create a user if not already exists.
        """
        existing_user = User.objects(clerk_id=clerk_id).first()
        if existing_user:
            return str(existing_user.id)

        user = User(
            clerk_id=clerk_id,
            email=email,
            name=name
        )
        user.save()
        return str(user.id)

    def get_user_by_id(self, user_id):
        return User.objects(id=user_id).first()

    def get_user_by_clerk_id(self, clerk_id):
        return User.objects(clerk_id=clerk_id).first()

    def update_user(self, user_id, update_data: dict):
        User.objects(id=user_id).update_one(**{f"set__{k}": v for k, v in update_data.items()})

    def delete_user(self, user_id):
        User.objects(id=user_id).delete()


    # ---------- TRANSACTIONS ----------

    def create_transaction(self, user, amount, transaction_type, description=None):
        transaction = Transaction(
            user=user,
            amount=amount,
            transaction_type=transaction_type,
            description=description
        )
        transaction.save()
        return str(transaction.id)

    def get_transaction(self, transaction_id):
        return Transaction.objects(id=transaction_id).first()

    def get_user_transactions(self, user):
        return list(Transaction.objects(user=user))


    # ---------- CREDIT HISTORY ----------

    def create_credit_record(self, user, record_type, amount=None, description=None, status="recorded"):
        record = CreditHistory(
            user=user,
            record_type=record_type,
            amount=amount,
            description=description,
            status=status
        )
        record.save()
        return str(record.id)

    def get_credit_history(self, user):
        return list(CreditHistory.objects(user=user))


    # ---------- UPLOADED DATA ----------

    def upload_data(self, user, data_payload: dict):
        uploaded = UploadedData(
            user=user,
            data=data_payload
        )
        uploaded.save()
        return str(uploaded.id)

    def get_uploaded_data(self, user):
        return list(UploadedData.objects(user=user))
