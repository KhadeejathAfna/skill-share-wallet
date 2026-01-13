# src/routes/data.py

from flask import Blueprint, request, jsonify
from src.models.uploaded_data import UploadedData
from src.models.credit_history import CreditHistory
from src.models.transaction import Transaction
import os
import traceback

data_bp = Blueprint('data', __name__)

# --------------------------
# HELPER: PROCESS FILE UPLOAD
# --------------------------
def process_file_upload(user_id, file, reward_amount=10):
    """
    Handles saving uploaded file, updating credit, and creating a transaction.
    Returns: uploaded_data, credit_history, transaction
    """
    user_id = str(user_id)  # ensure string format

    # --- 1️⃣ Save UploadedData ---
    uploaded_data = UploadedData(user_id=user_id, file_name=file.filename)
    uploaded_data.save()
    print(f"✅ UploadedData saved: id={uploaded_data.id}, user_id={user_id}, file={file.filename}")

    # Optional: save file to disk
    upload_folder = os.getenv('UPLOAD_FOLDER', './uploads')
    os.makedirs(upload_folder, exist_ok=True)
    file_path = os.path.join(upload_folder, file.filename)
    file.save(file_path)
    print(f"✅ File saved to disk at {file_path}")

    # --- 2️⃣ Update CreditHistory ---
    credit_history = CreditHistory.add_reward(
        user_id=user_id,
        description=f"File upload: {file.filename}",
        amount=reward_amount
    )
    print(f"✅ CreditHistory updated: user_id={user_id}, new_score={credit_history.credit_score}")

    # --- 3️⃣ Create Transaction ---
    transaction = Transaction(
        user_id=user_id,
        amount=reward_amount,
        transaction_type="reward"
    )
    transaction.save()
    print(f"✅ Transaction saved: id={transaction.id}, user_id={user_id}, amount={reward_amount}")

    return uploaded_data, credit_history, transaction


# --------------------------
# UPLOAD FILE ROUTE
# --------------------------
@data_bp.route('/upload', methods=['POST'])
def upload_file():
    user_id = request.form.get('user_id')
    file = request.files.get('file')

    if not user_id or not file:
        print(f"⚠️ Missing user_id or file. user_id={user_id}, file={file}")
        return jsonify({'error': 'User ID and file are required'}), 400

    try:
        uploaded_data, credit_history, transaction = process_file_upload(user_id, file)

        return jsonify({
            'message': 'File uploaded successfully',
            'uploaded_file': uploaded_data.file_name,
            'credit_score': credit_history.credit_score,
            'transaction_id': str(transaction.id)
        }), 201

    except Exception as e:
        print(f"ERROR /upload: {e}")
        traceback.print_exc()
        return jsonify({'error': 'Upload failed', 'detail': str(e)}), 500


# --------------------------
# GET FILES BY USER
# --------------------------
@data_bp.route('/files/<user_id>', methods=['GET'])
def get_files(user_id):
    try:
        files = UploadedData.objects(user_id=str(user_id)).order_by("-upload_date")
        return jsonify([{
            'id': str(f.id),
            'file_name': f.file_name,
            'upload_date': f.upload_date.isoformat()
        } for f in files]), 200
    except Exception as e:
        print(f"ERROR /files: {e}")
        traceback.print_exc()
        return jsonify({'error': 'Failed to fetch files', 'detail': str(e)}), 500
