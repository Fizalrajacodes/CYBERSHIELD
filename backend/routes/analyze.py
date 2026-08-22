from flask import Blueprint, jsonify, request
from services.scam_detector import detector
from utils.rate_limiter import rate_limit

analyze_bp = Blueprint("analyze", __name__)

@analyze_bp.route("/text", methods=["POST"])
@rate_limit(limit=20, window=3600)
def analyze_text():
    data = request.get_json(force=True)
    if not data or "text" not in data:
        return jsonify({"error": "Missing 'text' field"}), 400
    text = data.get("text", "")
    language = data.get("language", "en")
    if not isinstance(text, str) or len(text.strip()) == 0:
        return jsonify({"error": "Text must be a non-empty string"}), 400
    if len(text) > 50000:
        return jsonify({"error": "Text exceeds maximum length of 50000 characters"}), 400
    result = detector.analyze_text(text, language=language)
    from services.storage import get_storage
    storage = get_storage()
    record = {
        "input_type": "text",
        "text": text,
        "language": language,
        "category": result.get("category"),
        "risk_score": result.get("risk_score"),
        "risk_level": result.get("risk_level"),
        "confidence": result.get("confidence"),
        "detected_indicators": result.get("detected_indicators"),
        "timestamp": result.get("timestamp"),
        "model_version": result.get("model_version")
    }
    analysis_id = storage.save_analysis(record)
    result["analysis_id"] = analysis_id
    return jsonify(result), 200

@analyze_bp.route("/url", methods=["POST"])
@rate_limit(limit=30, window=3600)
def analyze_url():
    data = request.get_json(force=True)
    if not data or "url" not in data:
        return jsonify({"error": "Missing 'url' field"}), 400
    url = data.get("url", "")
    if not isinstance(url, str) or len(url.strip()) == 0:
        return jsonify({"error": "URL must be a non-empty string"}), 400
    if len(url) > 2048:
        return jsonify({"error": "URL exceeds maximum length of 2048 characters"}), 400
    result = detector.analyze_url(url)
    from services.storage import get_storage
    storage = get_storage()
    record = {
        "input_type": "url",
        "url": url,
        "category": result.get("category", "url_analysis"),
        "risk_score": result.get("risk_score"),
        "risk_level": result.get("risk_level"),
        "confidence": result.get("confidence", 70),
        "detected_indicators": [s.get("signal") for s in result.get("signals", [])],
        "timestamp": result.get("timestamp"),
        "model_version": result.get("model_version", "2.0.0-url")
    }
    analysis_id = storage.save_analysis(record)
    result["analysis_id"] = analysis_id
    return jsonify(result), 200

@analyze_bp.route("/screenshot", methods=["POST"])
@rate_limit(limit=10, window=3600)
def analyze_screenshot():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400
    allowed = {"png", "jpg", "jpeg", "gif", "webp"}
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in allowed:
        return jsonify({"error": f"Unsupported file type: {ext}. Allowed: {', '.join(sorted(allowed))}"}), 415
    try:
        result = detector.analyze_screenshot(file)
        from services.storage import get_storage
        storage = get_storage()
        record = {
            "input_type": "screenshot",
            "filename": file.filename,
            "category": result.get("category"),
            "risk_score": result.get("risk_score"),
            "risk_level": result.get("risk_level"),
            "confidence": result.get("confidence"),
            "detected_indicators": result.get("detected_indicators"),
            "timestamp": result.get("timestamp"),
            "model_version": result.get("model_version")
        }
        analysis_id = storage.save_analysis(record)
        result["analysis_id"] = analysis_id
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"Failed to process screenshot: {str(e)}"}), 500

@analyze_bp.route("/conversation", methods=["POST"])
@rate_limit(limit=15, window=3600)
def analyze_conversation():
    data = request.get_json(force=True)
    if not data or "messages" not in data:
        return jsonify({"error": "Missing 'messages' field"}), 400
    messages = data.get("messages", [])
    if not isinstance(messages, list) or len(messages) == 0:
        return jsonify({"error": "Messages must be a non-empty list"}), 400
    language = data.get("language", "en")
    result = detector.analyze_conversation(messages, language=language)
    from services.storage import get_storage
    storage = get_storage()
    record = {
        "input_type": "conversation",
        "message_count": len(messages),
        "category": result.get("category"),
        "risk_score": result.get("risk_score"),
        "risk_level": result.get("risk_level"),
        "confidence": result.get("confidence"),
        "detected_indicators": result.get("detected_indicators"),
        "escalation_detected": result.get("escalation_detected"),
        "timestamp": result.get("timestamp"),
        "model_version": result.get("model_version")
    }
    analysis_id = storage.save_analysis(record)
    result["analysis_id"] = analysis_id
    return jsonify(result), 200
