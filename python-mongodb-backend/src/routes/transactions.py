from flask import Blueprint, request, jsonify
from src.models.transaction import Transaction

transactions_bp = Blueprint("transactions", __name__)


@transactions_bp.route("/transactions", methods=["POST"])
def create_transaction():
    data = request.json or {}
    user_id = data.get("user_id")
    amount = data.get("amount")
    tx_type = data.get("transaction_type", "generic")

    if user_id is None or amount is None:
        return jsonify({"message": "user_id and amount are required"}), 400

    tx = Transaction(
        user_id=user_id,
        amount=amount,
        transaction_type=tx_type,
    )
    tx_id = tx.save()
    return jsonify({"message": "Transaction created successfully", "transaction_id": str(tx_id)}), 201


@transactions_bp.route("/transactions/<transaction_id>", methods=["GET"])
def get_transaction(transaction_id):
    transaction = Transaction.find_by_id(transaction_id)
    if transaction:
        return jsonify(transaction.to_dict()), 200
    return jsonify({"message": "Transaction not found"}), 404


@transactions_bp.route("/transactions/user/<user_id>", methods=["GET"])
def get_user_transactions(user_id):
    transactions = Transaction.find_by_user_id(user_id)
    return jsonify([t.to_dict() for t in transactions]), 200