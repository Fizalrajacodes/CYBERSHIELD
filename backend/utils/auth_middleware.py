from functools import wraps
from flask import request, jsonify
import logging

logger = logging.getLogger("cybershield.auth_middleware")

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
        if not token:
            return jsonify({"error": "Authentication token is missing"}), 401
        try:
            from models.auth import get_auth_manager
            auth_manager = get_auth_manager()
            token_data = auth_manager.validate_token(token)
            if not token_data:
                return jsonify({"error": "Invalid or expired token"}), 401
            request.user = token_data
        except Exception as e:
            logger.error(f"Token validation error: {e}")
            return jsonify({"error": "Authentication failed"}), 401
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not hasattr(request, "user") or request.user.get("role") != "admin":
            return jsonify({"error": "Admin access required"}), 403
        return f(*args, **kwargs)
    return decorated
