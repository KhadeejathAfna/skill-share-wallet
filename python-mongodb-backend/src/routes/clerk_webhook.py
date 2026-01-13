from flask import Blueprint, request, jsonify
from src.models.user import User

clerk_webhook = Blueprint("clerk_webhook", __name__)

@clerk_webhook.route("/webhook/clerk", methods=["POST"])
def clerk_webhook_handler():
    payload = request.json
    event_type = payload.get("type")
    data = payload.get("data", {})

    print("DEBUG event:", event_type)

    # ✅ ONLY handle user.created
    if event_type == "user.created":
        clerk_id = data.get("id")
        email_list = data.get("email_addresses", [])

        email = email_list[0]["email_address"] if email_list else None
        first_name = data.get("first_name", "")
        last_name = data.get("last_name", "")

        if not clerk_id or not email:
            return jsonify({"error": "Invalid payload"}), 400

        # Prevent duplicates
        if not User.objects(clerk_id=clerk_id).first():
            User(
                clerk_id=clerk_id,
                email=email,
                firstname=first_name,
                lastname=last_name
            ).save()
            print("✅ User saved to MongoDB")

    # Ignore everything else
    return jsonify({"status": "ok"}), 200
