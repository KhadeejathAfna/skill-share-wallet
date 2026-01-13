# src/database/database.py
import os
from mongoengine import connect

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "app_db")

connect(
    db=MONGO_DB_NAME,
    host=MONGO_URI
)

print(f"✅ MongoEngine connected to DB: {MONGO_DB_NAME}")
