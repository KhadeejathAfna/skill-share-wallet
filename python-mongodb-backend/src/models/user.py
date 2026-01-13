

# src/models/user.py

from datetime import datetime
from mongoengine import (
    Document,
    StringField,
    EmailField,
    DateTimeField
)

class User(Document):
    firstname = StringField(required=True)
    lastname = StringField(required=True)
    email = EmailField(required=True, unique=True)

    # Optional fields
    password = StringField()                 # for non-Clerk users
    clerk_id = StringField(unique=True, sparse=True)

    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {
        "collection": "users",
        "indexes": [
            "email",
            "clerk_id"
        ]
    }

    # --------------------------
    # SAVE (auto-update timestamp)
    # --------------------------
    def save(self, *args, **kwargs):
        self.updated_at = datetime.utcnow()
        return super(User, self).save(*args, **kwargs)

    # --------------------------
    # GETTERS
    # --------------------------
    @classmethod
    def get_by_id(cls, user_id):
        return cls.objects(id=user_id).first()

    @classmethod
    def get_by_email(cls, email):
        return cls.objects(email=email).first()

    @classmethod
    def get_by_clerk_id(cls, clerk_id):
        return cls.objects(clerk_id=clerk_id).first()

    # --------------------------
    # CLERK INTEGRATION
    # --------------------------
    @classmethod
    def create_or_update_from_clerk(cls, clerk_id, email, firstname, lastname):
        user = cls.objects(clerk_id=clerk_id).first()

        if user:
            user.email = email
            user.firstname = firstname or ""
            user.lastname = lastname or ""
            user.save()
            return user

        return cls(
            clerk_id=clerk_id,
            email=email,
            firstname=firstname or "",
            lastname=lastname or ""
        ).save()

    # --------------------------
    # UPDATE / DELETE
    # --------------------------
    @classmethod
    def update_user(cls, user_id, update_data: dict):
        update_data["updated_at"] = datetime.utcnow()
        return cls.objects(id=user_id).update_one(**{f"set__{k}": v for k, v in update_data.items()})

    @classmethod
    def delete_user(cls, user_id):
        return cls.objects(id=user_id).delete()
