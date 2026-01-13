from flask import Blueprint, request, jsonify
from src.models.credit_history import CreditHistory

credit_bp = Blueprint("credit", __name__)


@credit_bp.route("/credit/<user_id>", methods=["GET"])
def retrieve_credit_history(user_id):
    credit_history = CreditHistory.get_for_user(user_id)
    if credit_history:
        return (
            jsonify(
                {
                    "user_id": credit_history.user_id,
                    "credit_score": credit_history.credit_score,
                    "records": credit_history.records_as_list,
                }
            ),
            200,
        )
    return jsonify({"message": "Credit history not found"}), 404


@credit_bp.route("/credit/<user_id>", methods=["PUT"])
def modify_credit_score(user_id):
    data = request.get_json()
    new_score = data.get("credit_score")
    if new_score is None:
        return jsonify({"message": "Credit score is required"}), 400

    credit_history = CreditHistory.get_for_user(user_id)
    if not credit_history:
        credit_history = CreditHistory.create_for_user(user_id)

    try:
        credit_history.update_credit_score(new_score, user_id=user_id)
        return jsonify({"message": "Credit score updated successfully"}), 200
    except Exception as e:
        return jsonify({"message": "Failed to update credit score", "detail": str(e)}), 400