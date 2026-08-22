from flask import Blueprint, jsonify

demo_bp = Blueprint("demo", __name__)

EXAMPLES = {
    "otp_scam": {
        "id": "otp_scam",
        "title": "Fake Bank OTP Scam",
        "language": "en",
        "input_type": "text",
        "text": "Your bank account will be blocked in 10 minutes. Tell me the OTP immediately to avoid legal action. This is a confidential matter - do not discuss with anyone."
    },
    "digital_arrest": {
        "id": "digital_arrest",
        "title": "Digital Arrest Scam",
        "language": "en",
        "input_type": "text",
        "text": "This is Police Cyber Cell. Your Aadhaar was used in a money laundering case. A non-bailable warrant has been issued. Transfer 50000 rupees immediately to avoid arrest. Do not tell anyone or you will be arrested within 24 hours."
    },
    "upi_fraud": {
        "id": "upi_fraud",
        "title": "UPI Refund Scam",
        "language": "en",
        "input_type": "text",
        "text": "Hello, I am from Amazon customer care. Your order was failed and we need to refund. Please open your PhonePe app, enter your PIN and share the OTP with me. This is a limited time offer and your money will be deducted if you do not share the PIN now."
    },
    "fake_job": {
        "id": "fake_job",
        "title": "Fake Job Offer",
        "language": "en",
        "input_type": "text",
        "text": "Congratulations! You have been selected for a work-from-home data entry job paying 45000 per month. To secure your position, pay a one-time registration fee of 2999. Your offer letter will expire tonight."
    },
    "legitimate": {
        "id": "legitimate",
        "title": "Legitimate Transaction",
        "language": "en",
        "input_type": "text",
        "text": "Your HDFC Bank account ending 4521 has been debited INR 1,250.00 on 15-Aug-2026 for Flipkart India Pvt Ltd. If you did not authorize this transaction, call customer care at 18002586161."
    },
    "tamil_scam": {
        "id": "tamil_scam",
        "title": "Tamil Bank Scam",
        "language": "ta",
        "input_type": "text",
        "text": "உங்கள் வங்கி கணக்கு 10 நிமிடங்களுக்குள் நிறுத்தப்படும். உடனடியாக OTP சொல்லவும். இதை எவருக்கும் சொல்ல வேண்டாம்."
    },
    "tanglish_scam": {
        "id": "tanglish_scam",
        "title": "Tanglish Bank Scam",
        "language": "tanglish",
        "input_type": "text",
        "text": "Ungal bank account block aagapoguthu. OTP sollunga maatan. Police complaint pannuren nu solli thittanga. Ungaluku enna aachum na ename responsibility."
    }
}

@demo_bp.route("/examples", methods=["GET"])
def list_examples():
    return jsonify({
        "examples": [
            {
                "id": k,
                "title": v["title"],
                "language": v["language"],
                "input_type": v["input_type"]
            }
            for k, v in EXAMPLES.items()
        ]
    }), 200

@demo_bp.route("/examples/<example_id>", methods=["GET"])
def get_example(example_id: str):
    example = EXAMPLES.get(example_id)
    if not example:
        return jsonify({"error": "Example not found"}), 404
    return jsonify(example), 200
