import os
import sys
import logging
from datetime import datetime
from typing import Dict, Any, Optional

from flask import Flask, jsonify, request, Response
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("cybershield")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-me-in-production")
app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_CONTENT_LENGTH", 16 * 1024 * 1024))

CORS(app, resources={r"/api/*": {"origins": os.getenv("CORS_ORIGINS", "*")}})

@app.before_request
def before_request() -> Optional[Response]:
    if request.method == "OPTIONS":
        return Response()
    return None

@app.after_request
def after_request(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found", "path": request.path}), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "Method not allowed"}), 405

@app.errorhandler(413)
def payload_too_large(error):
    return jsonify({"error": "File too large. Maximum size is 16MB."}), 413

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return jsonify({"error": "Internal server error"}), 500

def init_extensions():
    mongodb_uri = os.getenv("MONGODB_URI", "")
    if mongodb_uri:
        try:
            from models.mongodb import init_mongodb
            db = init_mongodb(mongodb_uri, "cybershield")
            if db:
                logger.info("MongoDB initialized successfully")
                return
        except Exception as e:
            logger.warning(f"Could not initialize MongoDB: {e}")
    logger.info("Using in-memory storage (MongoDB not configured or unavailable)")

@app.route("/api/health", methods=["GET"])
def health_check() -> Dict[str, Any]:
    from services.storage import get_storage
    storage = get_storage()
    storage_type = storage.__class__.__name__
    return jsonify({
        "status": "healthy",
        "service": "CyberShield API",
        "version": os.getenv("APP_VERSION", "2.0.0"),
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "storage": storage_type,
        "features": {
            "text_analysis": True,
            "url_analysis": True,
            "ocr": True,
            "conversation_analysis": True,
            "social_engineering_detection": True,
            "authentication": True,
            "ml_classifier": True
        }
    })

@app.route("/api/", methods=["GET"])
def api_root() -> Dict[str, Any]:
    return jsonify({
        "service": "CyberShield API",
        "version": os.getenv("APP_VERSION", "2.0.0"),
        "endpoints": {
            "health": "GET /api/health",
            "analyze_text": "POST /api/analyze/text",
            "analyze_url": "POST /api/analyze/url",
            "analyze_screenshot": "POST /api/analyze/screenshot",
            "analyze_conversation": "POST /api/analyze/conversation",
            "get_analysis": "GET /api/analysis/:id",
            "submit_feedback": "POST /api/feedback",
            "dashboard": "GET /api/dashboard",
            "demo_examples": "GET /api/demo/examples",
            "register": "POST /api/auth/register",
            "login": "POST /api/auth/login",
            "logout": "POST /api/auth/logout",
            "refresh": "POST /api/auth/refresh",
            "current_user": "GET /api/auth/me",
            "admin_dashboard": "GET /api/admin/dashboard",
            "admin_analyses": "GET /api/admin/analyses",
            "admin_users": "GET /api/admin/users",
            "admin_verifications": "GET /api/admin/verifications",
            "admin_verification_phone": "GET /api/admin/verification/:phone",
            "admin_locations": "GET /api/admin/locations",
            "phone_request": "POST /api/auth/phone/request",
            "phone_verify": "POST /api/auth/phone/verify",
            "phone_history": "GET /api/auth/phone/history",
            "get_user_by_phone": "GET /api/auth/user/:phone"
        }
    })

def register_routes():
    from routes.analyze import analyze_bp
    from routes.analysis import analysis_bp
    from routes.feedback import feedback_bp
    from routes.dashboard import dashboard_bp
    from routes.demo import demo_bp
    from routes.auth import auth_bp
    from routes.admin import admin_bp

    app.register_blueprint(analyze_bp, url_prefix="/api/analyze")
    app.register_blueprint(analysis_bp, url_prefix="/api/analysis")
    app.register_blueprint(feedback_bp, url_prefix="/api")
    app.register_blueprint(dashboard_bp, url_prefix="/api")
    app.register_blueprint(demo_bp, url_prefix="/api/demo")
    app.register_blueprint(auth_bp, url_prefix="/api")
    app.register_blueprint(admin_bp, url_prefix="/api")
    logger.info("Routes registered successfully.")

try:
    register_routes()
except Exception as e:
    logger.warning(f"Some routes could not be registered: {e}")

if __name__ == "__main__":
    init_extensions()
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_ENV", "development") == "development"
    logger.info(f"Starting CyberShield API on port {port}")
    app.run(host="0.0.0.0", port=port, debug=debug)
