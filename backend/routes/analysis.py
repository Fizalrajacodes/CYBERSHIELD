from flask import Blueprint, jsonify, request
from services.storage import get_storage

analysis_bp = Blueprint("analysis", __name__)

@analysis_bp.route("/<analysis_id>", methods=["GET"])
def get_analysis(analysis_id: str):
    storage = get_storage()
    record = storage.find_analysis(analysis_id)
    if not record:
        return jsonify({"error": "Analysis not found"}), 404
    return jsonify(record), 200

@analysis_bp.route("/user/<user_id>", methods=["GET"])
def get_user_analyses(user_id: str):
    storage = get_storage()
    if hasattr(storage, "analyses_collection"):
        try:
            analyses = list(storage.analyses_collection.find(
                {"user_id": user_id},
                {"_id": 0, "id": 1, "category": 1, "risk_level": 1, "risk_score": 1, "timestamp": 1, "input_type": 1}
            ).sort("timestamp", -1).limit(50))
            return jsonify({"analyses": analyses}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    return jsonify({"analyses": []}), 200
