# src/models/credit_history.py
import os
from datetime import datetime
from mongoengine import (
    Document,
    StringField,
    IntField,
    DateTimeField,
    EmbeddedDocument,
    EmbeddedDocumentListField,
    ValidationError,
)

# ==========================
# EMBEDDED CREDIT RECORD
# ==========================
class CreditRecord(EmbeddedDocument):
    record_type = StringField(required=True)   # e.g., reward, loan, payment
    description = StringField()
    amount = IntField()
    date = DateTimeField(default=datetime.utcnow)
    status = StringField(default="recorded")


# ==========================
# CREDIT HISTORY DOCUMENT
# ==========================
class CreditHistory(Document):
    user_id = StringField(required=True, unique=True)  # ALWAYS store as string
    credit_score = IntField(default=300)
    history_records = EmbeddedDocumentListField(CreditRecord)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {
        "collection": "credit_history",
        "indexes": ["user_id"]
    }

    @property
    def records_as_list(self):
        """Return history records as list of dicts for JSON responses."""
        return [
            {
                "record_type": r.record_type,
                "description": r.description,
                "amount": r.amount,
                "date": r.date.isoformat(),
                "status": r.status,
            }
            for r in self.history_records
        ]

    # --------------------------
    # CREATE OR FETCH (ATOMIC)
    # --------------------------
    @classmethod
    def create_for_user(cls, user_id, initial_score=300):
        user_id = str(user_id)  # enforce string
        return cls.objects(user_id=user_id).modify(
            upsert=True,
            new=True,
            set_on_insert__credit_score=initial_score,
            set_on_insert__updated_at=datetime.utcnow()
        )

    # --------------------------
    # GET CREDIT HISTORY
    # --------------------------
    @classmethod
    def get_for_user(cls, user_id):
        user_id = str(user_id)
        return cls.objects(user_id=user_id).first()

    # --------------------------
    # ADD CREDIT RECORD
    # --------------------------
    def add_record(self, record_type, description, amount=None):
        self.history_records.append(
            CreditRecord(
                record_type=record_type,
                description=description,
                amount=amount,
                date=datetime.utcnow()
            )
        )
        self.updated_at = datetime.utcnow()
        self.save()

    # --------------------------
    # ADD REWARD AND INCREMENT SCORE
    # --------------------------
    @classmethod
    def add_reward(cls, user_id, description, amount=10):
        """
        Creates credit history if missing, adds a reward record, and bumps score.
        """
        user_id = str(user_id)
        history = cls.create_for_user(user_id)
        history.add_record("reward", description, amount)

        # Increment credit_score
        history.credit_score += amount
        history.updated_at = datetime.utcnow()
        history.save()
        return history

    # --------------------------
    # UPDATE CREDIT SCORE
    # --------------------------
    def update_credit_score(self, new_score):
        self.credit_score = int(new_score)
        self.updated_at = datetime.utcnow()
        self.save()


# ==========================
# EXAMPLE USAGE
# ==========================
if __name__ == "__main__":
    auth_user_id = "user_123456"

    # Create or fetch credit history
    credit = CreditHistory.create_for_user(auth_user_id)

    # Add record
    credit.add_record(
        record_type="reward",
        description="Signup bonus",
        amount=100
    )

    # Update score
    credit.update_credit_score(350)

    # Fetch and print
    fetched = CreditHistory.get_for_user(auth_user_id)
    print("User ID:", fetched.user_id)
    print("Credit Score:", fetched.credit_score)
    print("Records:", len(fetched.history_records))
