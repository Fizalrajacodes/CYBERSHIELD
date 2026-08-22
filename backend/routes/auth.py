from flask import Blueprint, jsonify, request
from models.auth import get_auth_manager, User
from services.phone import get_phone_service, format_phone_display
from utils.auth_middleware import token_required
import logging

logger = logging.getLogger("cybershield.auth_routes")
auth_bp = Blueprint("auth", __name__)

def _get_users_collection(storage):
    if hasattr(storage, "users_collection"):
        return storage.users_collection
    if hasattr(storage, "analyses_collection"):
        return storage.analyses_collection
    return None

def _find_user_by_email(storage, email):
    users_collection = _get_users_collection(storage)
    if users_collection is not None:
        return users_collection.find_one({"email": email})
    return None

def _save_user(storage, user_data):
    users_collection = _get_users_collection(storage)
    if users_collection is not None:
        users_collection.insert_one(user_data)

@auth_bp.route("/auth/register", methods=["POST"])
def register():
    data = request.get_json(force=True)
    if not data:
        return jsonify({"error": "Missing request body"}), 400
    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    if not username or not email or not password:
        return jsonify({"error": "Username, email, and password are required"}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400
    role = "user"
    auth_manager = get_auth_manager()
    if _find_user_by_email(auth_manager.storage, email):
        return jsonify({"error": "User already exists"}), 409
    user_id = f"USR-{__import__('datetime').datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    password_hash = auth_manager.hash_password(password)
    user = User(user_id=user_id, username=username, email=email, password_hash=password_hash, role=role)
    user_data = user.to_dict(include_sensitive=True)
    _save_user(auth_manager.storage, user_data)
    token = auth_manager.generate_token(user.user_id, user.role)
    return jsonify({
        "message": "User registered successfully",
        "user": user.to_dict(),
        "token": token
    }), 201

@auth_bp.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json(force=True)
    if not data:
        return jsonify({"error": "Missing request body"}), 400
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400
    auth_manager = get_auth_manager()
    user_record = _find_user_by_email(auth_manager.storage, email)
    if not user_record:
        return jsonify({"error": "Invalid email or password"}), 401
    if not auth_manager.verify_password(password, user_record.get("password_hash", "")):
        return jsonify({"error": "Invalid email or password"}), 401
    token = auth_manager.generate_token(user_record["user_id"], user_record.get("role", "user"))
    return jsonify({
        "message": "Login successful",
        "token": token,
        "user": {
            "user_id": user_record["user_id"],
            "username": user_record["username"],
            "email": user_record["email"],
            "role": user_record.get("role", "user")
        }
    }), 200

@auth_bp.route("/auth/refresh", methods=["POST"])
@token_required
def refresh():
    token = request.headers.get("Authorization", "").split(" ")[1]
    auth_manager = get_auth_manager()
    token_data = auth_manager.validate_token(token)
    if not token_data:
        return jsonify({"error": "Invalid token"}), 401
    new_token = auth_manager.generate_token(token_data["user_id"], token_data["role"])
    return jsonify({"token": new_token}), 200

@auth_bp.route("/auth/logout", methods=["POST"])
@token_required
def logout():
    token = request.headers.get("Authorization", "").split(" ")[1]
    auth_manager = get_auth_manager()
    auth_manager.revoke_token(token)
    return jsonify({"message": "Logged out successfully"}), 200

@auth_bp.route("/auth/me", methods=["GET"])
@token_required
def get_current_user():
    return jsonify({"user": request.user}), 200

@auth_bp.route("/auth/admin-login", methods=["POST"])
def admin_login():
    data = request.get_json(force=True)
    if not data:
        return jsonify({"error": "Missing request body"}), 400
    username = data.get("username", "").strip()
    password = data.get("password", "")
    ADMIN_USERNAME = "admin"
    ADMIN_PASSWORD = "CyberShield2026!"
    if username != ADMIN_USERNAME or password != ADMIN_PASSWORD:
        return jsonify({"error": "Invalid admin credentials"}), 401
    auth_manager = get_auth_manager()
    admin_user_id = "ADM-001"
    token = auth_manager.generate_token(admin_user_id, "admin")
    return jsonify({
        "message": "Admin login successful",
        "token": token,
        "user": {
            "user_id": admin_user_id,
            "username": ADMIN_USERNAME,
            "email": "admin@cybershield.local",
            "role": "admin"
        }
    }), 200


@auth_bp.route("/auth/phone/request", methods=["POST"])
def request_phone_verification():
    data = request.get_json(force=True)
    if not data:
        return jsonify({"error": "Missing request body"}), 400
    phone = data.get("phone", "").strip()
    if not phone:
        return jsonify({"error": "Phone number is required"}), 400
    auth_manager = get_auth_manager()
    user_id = None
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
        token_data = auth_manager.validate_token(token)
        if token_data:
            user_id = token_data.get("user_id")
    phone_service = get_phone_service()
    result = phone_service.request_verification(phone, user_id)
    if not result["success"]:
        return jsonify({"error": result["error"]}), 400
    return jsonify({
        "message": result["message"],
        "otp": result["otp"],
        "expires_in": result["expires_in"],
        "phone_normalized": result["phone_normalized"]
    }), 200


@auth_bp.route("/auth/phone/verify", methods=["POST"])
def verify_phone_otp():
    data = request.get_json(force=True)
    if not data:
        return jsonify({"error": "Missing request body"}), 400
    phone = data.get("phone", "").strip()
    otp = data.get("otp", "").strip()
    if not phone or not otp:
        return jsonify({"error": "Phone number and OTP are required"}), 400
    phone_service = get_phone_service()
    result = phone_service.verify_otp(phone, otp)
    if not result["success"]:
        return jsonify({"error": result["error"]}), 400
    return jsonify({
        "message": result["message"],
        "phone": result["phone"],
        "phone_display": format_phone_display(phone_service._normalize(phone)),
        "verified_at": result["verified_at"],
        "location": result.get("location", {}),
        "user_id": result.get("user_id")
    }), 200


@auth_bp.route("/auth/user/<phone>", methods=["GET"])
@token_required
def get_user_by_phone(phone):
    phone_service = get_phone_service()
    result = phone_service.get_user_details(phone)
    if not result["success"]:
        return jsonify({"error": result["error"]}), 404
    return jsonify(result), 200


@auth_bp.route("/auth/phone/history", methods=["GET"])
@token_required
def phone_verification_history():
    phone_service = get_phone_service()
    history = phone_service.get_all_verified_phones()
    return jsonify({"verifications": history, "total": len(history)}), 200
