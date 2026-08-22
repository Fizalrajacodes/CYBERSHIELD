import re
import random
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

logger = logging.getLogger("cybershield.phone")

INDIA_PHONE_PATTERN = r"^(\+91|91|0)?[6-9]\d{9}$"

def normalize_phone_number(phone: str) -> str:
    cleaned = re.sub(r"[\s\-().]", "", phone.strip())
    if cleaned.startswith("0") and len(cleaned) == 11:
        cleaned = "91" + cleaned[1:]
    if cleaned.startswith("91") and len(cleaned) == 12:
        pass
    elif cleaned.startswith("+91") and len(cleaned) == 13:
        cleaned = cleaned[1:]
    if len(cleaned) == 10 and cleaned[0] in "6789":
        cleaned = "91" + cleaned
    return cleaned

def is_valid_indian_phone(phone: str) -> bool:
    normalized = normalize_phone_number(phone)
    return bool(re.match(INDIA_PHONE_PATTERN, normalized)) and len(normalized) == 12 and normalized[0] == "9" and normalized[1] in "1"

def format_phone_display(normalized: str) -> str:
    if len(normalized) == 12 and normalized.startswith("91"):
        return "+91 " + normalized[2][:5] + " " + normalized[7:]
    return normalized

def generate_otp(length: int = 6) -> str:
    return "".join(random.choices("0123456789", k=length))

class PhoneVerificationService:
    OTP_EXPIRY_MINUTES = 5

    def __init__(self):
        self.otp_store: Dict[str, Dict[str, Any]] = {}
        self.verified_phones: Dict[str, Dict[str, Any]] = {}

    def _normalize(self, phone: str) -> str:
        return normalize_phone_number(phone)

    def request_verification(self, phone: str, user_id: Optional[str] = None) -> Dict[str, Any]:
        normalized = self._normalize(phone)
        if not is_valid_indian_phone(phone):
            return {"success": False, "error": "Invalid phone number format"}
        otp = generate_otp()
        now = datetime.utcnow()
        self.otp_store[normalized] = {
            "otp": otp,
            "created_at": now.isoformat() + "Z",
            "expires_at": (now + timedelta(minutes=self.OTP_EXPIRY_MINUTES)).isoformat() + "Z",
            "attempts": 0,
            "user_id": user_id
        }
        logger.info(f"OTP {otp} generated for {normalized} (demo mode)")
        return {
            "success": True,
            "message": "OTP generated successfully",
            "otp": otp,
            "expires_in": self.OTP_EXPIRY_MINUTES * 60,
            "phone_normalized": normalized
        }

    def verify_otp(self, phone: str, otp: str) -> Dict[str, Any]:
        normalized = self._normalize(phone)
        record = self.otp_store.get(normalized)
        if not record:
            return {"success": False, "error": "No verification requested for this number"}
        now = datetime.utcnow()
        expires_at = datetime.fromisoformat(record["expires_at"].replace("Z", ""))
        if now > expires_at:
            del self.otp_store[normalized]
            return {"success": False, "error": "OTP has expired. Please request a new one."}
        record["attempts"] += 1
        if record["attempts"] > 3:
            del self.otp_store[normalized]
            return {"success": False, "error": "Too many attempts. Please request a new OTP."}
        if record["otp"] != otp:
            return {"success": False, "error": "Invalid OTP. Please try again."}
        user_id = record.get("user_id")
        self.verified_phones[normalized] = {
            "phone": normalized,
            "user_id": user_id,
            "verified_at": now.isoformat() + "Z",
            "location": self._derive_location_info(normalized)
        }
        del self.otp_store[normalized]
        return {
            "success": True,
            "message": "Phone number verified successfully",
            "phone": normalized,
            "verified_at": now.isoformat() + "Z",
            "location": self._derive_location_info(normalized),
            "user_id": user_id
        }

    def _derive_location_info(self, phone_normalized: str) -> Dict[str, Any]:
        circles = {
            "6": ("Tamil Nadu", "Chennai"),
            "7": ("Tamil Nadu / Puducherry / Kerala", "Chennai"),
            "8": ("Karnataka / Telangana / Andhra Pradesh", "Bangalore"),
            "9": ("Maharashtra / Gujarat / Madhya Pradesh / Delhi NCR", "Mumbai"),
        }
        if len(phone_normalized) >= 3 and phone_normalized[2:].isdigit():
            prefix = phone_normalized[2]
            circle = circles.get(prefix, ("Unknown", "Unknown"))
            return {
                "region": circle[0],
                "circle": circle[1],
                "state": circle[0],
                "country": "India",
                "latitude": round(20.5937 + random.uniform(-8, 8), 4),
                "longitude": round(78.9629 + random.uniform(-8, 8), 4),
                "note": "Approximate region derived from mobile prefix (demo data)"
            }
        return {"region": "Unknown", "country": "India", "note": "Could not derive location"}

    def get_user_details(self, phone: str) -> Dict[str, Any]:
        normalized = self._normalize(phone)
        record = self.verified_phones.get(normalized)
        if not record:
            return {"success": False, "error": "Phone number not verified. Please verify first."}
        user_id = record.get("user_id")
        user_info = None
        if user_id:
            from models.auth import get_auth_manager
            auth_manager = get_auth_manager()
            user_info = self._find_user_by_id(auth_manager, user_id)
        return {
            "success": True,
            "phone": normalized,
            "phone_display": format_phone_display(normalized),
            "verified_at": record["verified_at"],
            "location": record.get("location", {}),
            "user": user_info,
            "status": "verified"
        }

    def _find_user_by_id(self, auth_manager, user_id):
        storage = auth_manager.storage
        if hasattr(storage, "users_collection"):
            for u in storage.users_collection.__iter__() if hasattr(storage.users_collection, "__iter__") else []:
                if isinstance(u, dict) and u.get("user_id") == user_id:
                    result = u.copy()
                    result.pop("password_hash", None)
                    result.pop("_id", None)
                    return result
        if hasattr(storage, "users"):
            user = storage.users.get(user_id)
            if user:
                result = user.copy()
                result.pop("password_hash", None)
                result.pop("_id", None)
                return result
        return None

    def get_verification_history(self, phone: str) -> Dict[str, Any]:
        normalized = self._normalize(phone)
        record = self.verified_phones.get(normalized)
        if not record:
            return {"success": False, "error": "No verification record found"}
        return {"success": True, "verification": record}

    def get_all_verified_phones(self) -> list:
        return list(self.verified_phones.values())


_phone_service: Optional[PhoneVerificationService] = None

def get_phone_service() -> PhoneVerificationService:
    global _phone_service
    if _phone_service is None:
        _phone_service = PhoneVerificationService()
    return _phone_service
