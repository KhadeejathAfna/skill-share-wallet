
from datetime import datetime
from mongoengine import (
    Document,
    StringField,
    IntField,
    DateTimeField
)

class Transaction(Document):
    user_id = StringField(required=True)   # Clerk ID or app-level user ID
    amount = IntField(required=True)
    transaction_type = StringField(default="generic")
    timestamp = DateTimeField(default=datetime.utcnow)

    meta = {
        "collection": "transactions",
        "indexes": [
            "user_id",
            "-timestamp"
        ]
    }

    # --------------------------
    # SERIALIZATION
    # --------------------------
    def to_dict(self):
        return {
            "id": str(self.id),
            "user_id": self.user_id,
            "amount": self.amount,
            "transaction_type": self.transaction_type,
            "timestamp": self.timestamp.isoformat(),
        }

    # --------------------------
    # QUERIES
    # --------------------------
    @classmethod
    def find_by_id(cls, transaction_id):
        return cls.objects(id=transaction_id).first()

    @classmethod
    def find_by_user_id(cls, user_id):
        return cls.objects(user_id=user_id).order_by("-timestamp")
