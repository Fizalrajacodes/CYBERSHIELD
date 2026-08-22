from flask import Blueprint, jsonify, request
from services.storage import get_storage

feedback_bp = Blueprint("feedback", __name__)

@feedback_bp.route("/feedback", methods=["POST"])
def submit_feedback():
    data = request.get_json(force=True)
    if not data:
        return jsonify({"error": "Missing request body"}), 400
    analysis_id = data.get("analysis_id")
    feedback_type = data.get("feedback_type")
    comment = data.get("comment", "")
    if not analysis_id or not feedback_type:
        return jsonify({"error": "Missing required fields: analysis_id, feedback_type"}), 400
    storage = get_storage()
    storage.save_feedback({
        "analysis_id": analysis_id,
        "feedback_type": feedback_type,
        "comment": comment,
        "timestamp": __import__("datetime").datetime.utcnow().isoformat() + "Z"
    })
    return jsonify({"status": "success", "message": "Feedback received"}), 201
