from flask import Blueprint, jsonify, request
from services.storage import get_storage
from services.phone import get_phone_service
from utils.auth_middleware import token_required, admin_required
import logging

logger = logging.getLogger("cybershield.admin")
admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/admin/dashboard", methods=["GET"])
@token_required
@admin_required
def admin_dashboard():
    storage = get_storage()
    stats = storage.get_dashboard_stats()
    return jsonify({
        "stats": stats,
        "message": "Admin dashboard data. Sensitive content is not included."
    }), 200

@admin_bp.route("/admin/analyses", methods=["GET"])
@token_required
@admin_required
def list_analyses():
    storage = get_storage()
    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 50))
    if hasattr(storage, "analyses_collection"):
        try:
            skip = (page - 1) * limit
            cursor = storage.analyses_collection.find(
                {},
                {
                    "_id": 0,
                    "id": 1,
                    "category": 1,
                    "risk_level": 1,
                    "risk_score": 1,
                    "timestamp": 1,
                    "input_type": 1,
                    "language": 1,
                    "model_version": 1,
                    "confidence": 1
                }
            ).sort("timestamp", -1).skip(skip).limit(limit)
            analyses = list(cursor)
            total = storage.analyses_collection.count_documents({})
            return jsonify({
                "analyses": analyses,
                "total": total,
                "page": page,
                "limit": limit,
                "privacy_note": "User input text is not included in admin view for privacy."
            }), 200
        except Exception as e:
            logger.error(f"Failed to list analyses: {e}")
    return jsonify({"analyses": [], "total": 0, "page": page, "limit": limit}), 200

@admin_bp.route("/admin/feedback", methods=["GET"])
@token_required
@admin_required
def list_feedback():
    storage = get_storage()
    if hasattr(storage, "feedbacks_collection"):
        try:
            feedbacks = list(storage.feedbacks_collection.find(
                {},
                {"_id": 0, "analysis_id": 1, "feedback_type": 1, "comment": 1, "timestamp": 1}
            ).sort("timestamp", -1).limit(100))
            return jsonify({"feedback": feedbacks}), 200
        except Exception as e:
            logger.error(f"Failed to list feedback: {e}")
    return jsonify({"feedback": []}), 200

@admin_bp.route("/admin/feedback", methods=["POST"])
@token_required
@admin_required
def respond_to_feedback():
    data = request.get_json(force=True)
    if not data:
        return jsonify({"error": "Missing request body"}), 400
    analysis_id = data.get("analysis_id")
    response = data.get("response", "")
    if not analysis_id or not response:
        return jsonify({"error": "analysis_id and response are required"}), 400
    if hasattr(get_storage(), "feedbacks_collection"):
        try:
            get_storage().feedbacks_collection.insert_one({
                "analysis_id": analysis_id,
                "admin_response": response,
                "admin_id": request.user.get("user_id"),
                "timestamp": __import__("datetime").datetime.utcnow().isoformat() + "Z"
            })
            return jsonify({"message": "Response recorded"}), 201
        except Exception as e:
            logger.error(f"Failed to save admin response: {e}")
    return jsonify({"message": "Response recorded (in-memory)"}), 201

@admin_bp.route("/admin/risk-distribution", methods=["GET"])
@token_required
@admin_required
def risk_distribution():
    storage = get_storage()
    stats = storage.get_dashboard_stats()
    return jsonify({
        "risk_distribution": stats.get("risk_distribution", {}),
        "categories": stats.get("categories", {})
    }), 200

@admin_bp.route("/admin/users", methods=["GET"])
@token_required
@admin_required
def list_users():
    storage = get_storage()
    if hasattr(storage, "users_collection"):
        try:
            users = list(storage.users_collection.find(
                {},
                {"_id": 0, "user_id": 1, "username": 1, "email": 1, "role": 1, "is_active": 1, "created_at": 1}
            ).limit(100))
            return jsonify({"users": users, "privacy_note": "Password hashes are never exposed."}), 200
        except Exception as e:
            logger.error(f"Failed to list users: {e}")
    return jsonify({"users": [], "privacy_note": "Password hashes are never exposed."}), 200

@admin_bp.route("/admin/verifications", methods=["GET"])
@token_required
@admin_required
def list_verifications():
    phone_service = get_phone_service()
    verifications = phone_service.get_all_verified_phones()
    return jsonify({
        "verifications": verifications,
        "total": len(verifications),
        "message": "Phone verification records with location data"
    }), 200

@admin_bp.route("/admin/verification/<phone>", methods=["GET"])
@token_required
@admin_required
def get_verification(phone):
    phone_service = get_phone_service()
    result = phone_service.get_verification_history(phone)
    if not result["success"]:
        return jsonify({"error": result["error"]}), 404
    return jsonify(result), 200

@admin_bp.route("/admin/locations", methods=["GET"])
@token_required
@admin_required
def get_locations():
    phone_service = get_phone_service()
    verifications = phone_service.get_all_verified_phones()
    locations = [
        {
            "phone": v.get("phone", ""),
            "user_id": v.get("user_id"),
            "verified_at": v.get("verified_at", ""),
            "location": v.get("location", {})
        }
        for v in verifications
    ]
    return jsonify({
        "locations": locations,
        "total": len(locations)
    }), 200
