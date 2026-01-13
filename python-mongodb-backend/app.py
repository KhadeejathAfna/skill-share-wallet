from flask import Flask, request, jsonify, session
from flask_cors import CORS
from bson.objectid import ObjectId
import traceback

from mongoengine import get_db  # MongoEngine raw DB access

# -----------------------------
# MODELS
# -----------------------------
from src.models.user import User
from src.models.credit_history import CreditHistory
from src.models.transaction import Transaction
from src.models.uploaded_data import UploadedData
from src.database.database import *  # make sure MongoEngine connect() is called here

# -----------------------------
# APP CONFIG
# -----------------------------
app = Flask(__name__)
app.secret_key = "dev-secret-key"  # required for session
CORS(app, supports_credentials=True)  # allow cookies for session

# -----------------------------
# HELPERS
# -----------------------------
def _to_objectid(val):
    """Convert input to ObjectId if possible."""
    try:
        return ObjectId(val)
    except Exception:
        try:
            return ObjectId(str(getattr(val, "id", getattr(val, "_id", None))))
        except Exception:
            return None

# -----------------------------
# SIGNUP
# -----------------------------
@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    try:
        user = User(
            firstname=data["firstname"],
            lastname=data["lastname"],
            email=data["email"],
            password=data["password"]
        )
        save_result = user.save()
        user_obj_id = _to_objectid(save_result) or _to_objectid(user)

        if not user_obj_id:
            return jsonify({"error": "failed to determine user id"}), 500

        CreditHistory.create_for_user(str(user_obj_id))
        session["user_id"] = str(user_obj_id)

        return jsonify({"message": "signup successful", "user_id": str(user_obj_id)}), 201

    except Exception as e:
        print("ERROR signup:", repr(e))
        traceback.print_exc()
        return jsonify({"error": "signup failed", "detail": str(e)}), 500

# -----------------------------
# LOGIN
# -----------------------------
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    try:
        user = User.get_user_by_email(data["email"])
        if not user or user["password"] != data["password"]:
            return jsonify({"error": "invalid credentials"}), 401

        session["user_id"] = str(user["_id"])
        return jsonify({"message": "login successful"}), 200

    except Exception as e:
        print("ERROR login:", repr(e))
        traceback.print_exc()
        return jsonify({"error": "login failed", "detail": str(e)}), 500

# -----------------------------
# LOGOUT
# -----------------------------
@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "logged out"}), 200

# -----------------------------
# DB HEALTH CHECK
# -----------------------------
@app.route("/health/db", methods=["GET"])
def health_db():
    try:
        db = get_db()  # MongoEngine raw DB access
        # Ping the database
        db.command("ping")
        # Count users
        users_count = db.users.count_documents({})
        return jsonify({"mongo": "ok", "database": db.name, "users_collection_count": users_count}), 200
    except Exception as e:
        print("ERROR /health/db:", repr(e))
        traceback.print_exc()
        return jsonify({"mongo": "error", "detail": str(e)}), 500

# -----------------------------
# TEST CREATE USER
# -----------------------------
@app.route("/test/create-user", methods=["POST"])
def test_create_user():
    try:
        db = get_db()
        test_user = {
            "clerk_id": "test_user_123",
            "email": "test@example.com",
            "firstname": "Test",
            "lastname": "User"
        }
        result = db.users.insert_one(test_user)
        saved_user = db.users.find_one({"_id": result.inserted_id})
        return jsonify({
            "success": True,
            "message": "Test user created",
            "user_id": str(result.inserted_id),
            "user": saved_user,
            "database": db.name,
            "collection": "users"
        }), 200
    except Exception as e:
        print("ERROR test_create_user:", repr(e))
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# -----------------------------
# GET CREDIT HISTORY
# -----------------------------
@app.route("/credit", methods=["GET"])
def get_credit():
    if "user_id" not in session:
        return jsonify({"error": "not logged in"}), 401

    user_id = session["user_id"]
    credit = CreditHistory.get_for_user(user_id)
    if not credit:
        return jsonify({"credit_score": 300, "records": []})

    return jsonify({
        "credit_score": credit.credit_score,
        "records": [
            {"record_type": r.record_type, "amount": r.amount, "date": r.date.isoformat()}
            for r in credit.history_records
        ]
    })

# -----------------------------
# CLERK WEBHOOK
# -----------------------------
@app.route("/webhook/clerk", methods=["GET", "OPTIONS", "POST"])
def clerk_webhook():
    if request.method == "OPTIONS":
        response = jsonify({"status": "ok"})
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        response.headers.add("Access-Control-Allow-Headers", "Content-Type, Authorization")
        return response, 200

    if request.method == "GET":
        return jsonify({"status": "ok", "message": "Webhook endpoint accessible"}), 200

    # POST
    try:
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 400
        data = request.json
        event_type = data.get("type")
        user_data = data.get("data", {})

        if event_type == "user.created":
            clerk_id = user_data.get("id")
            email = user_data.get("email_addresses", [{}])[0].get("email_address") if user_data.get("email_addresses") else None
            firstname = user_data.get("first_name", "")
            lastname = user_data.get("last_name", "")
            if not clerk_id or not email:
                return jsonify({"error": "Missing required fields"}), 400

            user = User.create_or_update_from_clerk(clerk_id, email, firstname, lastname)
            CreditHistory.create_for_user(str(user["_id"]))
            return jsonify({"success": True, "message": "User created"}), 200

        elif event_type == "user.updated":
            clerk_id = user_data.get("id")
            email = user_data.get("email_addresses", [{}])[0].get("email_address") if user_data.get("email_addresses") else None
            firstname = user_data.get("first_name", "")
            lastname = user_data.get("last_name", "")
            if not clerk_id or not email:
                return jsonify({"error": "Missing required fields"}), 400

            User.create_or_update_from_clerk(clerk_id, email, firstname, lastname)
            return jsonify({"success": True, "message": "User updated"}), 200

        return jsonify({"success": True, "message": f"Event '{event_type}' not handled"}), 200

    except Exception as e:
        print("ERROR clerk_webhook:", repr(e))
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# -----------------------------
# SYNC CLERK USER (FRONTEND)
# -----------------------------
@app.route("/sync-clerk-user", methods=["POST"])
def sync_clerk_user():
    try:
        data = request.json
        clerk_id = data.get("clerk_id")
        email = data.get("email")
        firstname = data.get("firstname", "")
        lastname = data.get("lastname", "")

        if not clerk_id or not email:
            return jsonify({"error": "Missing clerk_id or email"}), 400

        user = User.create_or_update_from_clerk(clerk_id, email, firstname, lastname)
        if not CreditHistory.get_for_user(str(user["_id"])):
            CreditHistory.create_for_user(str(user["_id"]))

        return jsonify({"success": True, "message": "User synced", "user_id": str(user["_id"]), "clerk_id": clerk_id}), 200

    except Exception as e:
        print("ERROR sync_clerk_user:", repr(e))
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# -----------------------------
# RUN SERVER
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
