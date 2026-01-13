
# src/models/uploaded_data.py

from datetime import datetime
from mongoengine import (
    Document,
    StringField,
    DateTimeField
)

class UploadedData(Document):
    user_id = StringField(required=True)      # Clerk ID or app-level user ID
    file_name = StringField(required=True)
    upload_date = DateTimeField(default=datetime.utcnow)

    meta = {
        "collection": "uploaded_data",
        "indexes": [
            "user_id",
            "-upload_date"
        ]
    }

    # --------------------------
    # SERIALIZATION
    # --------------------------
    def to_dict(self):
        return {
            "id": str(self.id),
            "user_id": self.user_id,
            "file_name": self.file_name,
            "upload_date": self.upload_date.isoformat(),
        }

    # --------------------------
    # QUERIES
    # --------------------------
    @classmethod
    def get_by_user_id(cls, user_id):
        return cls.objects(user_id=user_id).order_by("-upload_date")

    @classmethod
    def delete_by_file_name(cls, file_name):
        return cls.objects(file_name=file_name).delete()
