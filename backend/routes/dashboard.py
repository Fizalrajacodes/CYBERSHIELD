from flask import Blueprint, jsonify
from services.storage import get_storage

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/dashboard", methods=["GET"])
def get_dashboard():
    storage = get_storage()
    stats = storage.get_dashboard_stats()
    return jsonify(stats), 200
