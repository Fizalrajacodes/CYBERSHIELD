import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from services.scam_detector import ScamDetector

detector = ScamDetector()

class TestScamDetector:
    def test_otp_scam_detected(self):
        result = detector.analyze_text("Your bank account will be blocked in 10 minutes. Tell me the OTP immediately to avoid legal action.")
        assert result["verdict"] == "SCAM_DETECTED"
        assert result["risk_level"] in ["HIGH", "CRITICAL"]
        assert "Otp Harvest" in result["detected_indicators"]
        assert "Urgency" in result["detected_indicators"]

    def test_phishing_url_analysis(self):
        result = detector.analyze_url("http://192.168.1.1/login")
        assert result["risk_level"] in ["MEDIUM", "HIGH", "CRITICAL"]
        assert result["verdict"] in ["MEDIUM_RISK", "HIGH_RISK", "CRITICAL_RISK"]

    def test_safe_url_analysis(self):
        result = detector.analyze_url("https://google.com")
        assert result["risk_level"] == "LOW"
        assert result["verdict"] == "LOW_RISK"

    def test_digital_arrest_scam(self):
        result = detector.analyze_text("This is Police Cyber Cell. Your Aadhaar was used in money laundering. Non-bailable warrant issued. Transfer 50000 rupees immediately.")
        assert result["verdict"] == "SCAM_DETECTED"
        assert result["category"] == "digital_arrest_scam"
        assert result["risk_level"] in ["HIGH", "CRITICAL"]

    def test_legitimate_notification(self):
        result = detector.analyze_text("Your HDFC Bank account ending 4521 has been debited INR 1,250 on 15-Aug-2026 for Flipkart India Pvt Ltd.")
        assert result["risk_level"] == "LOW"
        assert result["verdict"] == "LOW_RISK"

    def test_tamil_scam(self):
        result = detector.analyze_text("உங்கள் வங்கி கணக்கு 10 நிமிடங்களுக்குள் நிறுத்தப்படும். உடனடியாக OTP சொல்லவும்.", language="ta")
        assert result["language"] == "ta"
        assert result["verdict"] in ["SCAM_DETECTED", "SUSPICIOUS"]
        assert result["risk_level"] in ["HIGH", "MEDIUM", "CRITICAL"]

    def test_tanglish_scam(self):
        result = detector.analyze_text("Ungal bank account block aagapoguthu. OTP sollunga maatan. Police complaint pannuren nu solli thittanga.", language="tanglish")
        assert result["language"] == "tanglish"
        assert result["verdict"] == "SCAM_DETECTED"

    def test_empty_input(self):
        result = detector.analyze_text("")
        assert result["verdict"] == "INSUFFICIENT_EVIDENCE"

    def test_conversation_escalation(self):
        messages = [
            {"text": "Hello, I am calling from the bank. Your account will be blocked.", "sender": "them"},
            {"text": "Tell me the OTP now to verify your identity.", "sender": "them"},
            {"text": "Transfer 50000 to this account immediately to avoid legal action.", "sender": "them"}
        ]
        result = detector.analyze_conversation(messages)
        assert result["escalation_detected"] is True
        assert result["verdict"] == "SCAM_ESCALATION_DETECTED"

    def test_job_scam(self):
        result = detector.analyze_text("Congratulations! You have been selected for a work-from-home job paying 45000 per month. Pay one-time registration fee of 2999.")
        assert result["category"] == "job_scam"
        assert result["risk_level"] in ["MEDIUM", "HIGH"]

    def test_upi_fraud(self):
        result = detector.analyze_text("I am from customer care. Your order failed. Open your PhonePe app, enter your UPI PIN and share the OTP with me immediately.")
        assert result["category"] in ["upi_fraud", "otp_fraud"]
        assert result["risk_level"] in ["HIGH", "CRITICAL"]

    def test_lookalike_url(self):
        result = detector.analyze_url("https://go0gle.com/login")
        signals = [s["signal"] for s in result.get("signals", [])]
        assert any("Lookalike" in s or "lookalike" in s for s in signals)

    def test_insufficient_evidence(self):
        result = detector.analyze_text("Hello, how are you doing today?")
        assert result["verdict"] == "INSUFFICIENT_EVIDENCE"
        assert result["risk_level"] == "LOW"
