import hashlib
import secrets
from datetime import datetime
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger("cybershield.auth")

class User:
    def __init__(self, user_id: str, username: str, email: str, password_hash: str, role: str = "user", created_at: Optional[str] = None):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.role = role
        self.created_at = created_at or datetime.utcnow().isoformat() + "Z"
        self.is_active = True

    def to_dict(self, include_sensitive: bool = False) -> Dict[str, Any]:
        data = {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at
        }
        if include_sensitive:
            data["password_hash"] = self.password_hash
        return data

class AuthManager:
    def __init__(self, storage):
        self.storage = storage
        self.active_tokens: Dict[str, Dict] = {}

    def hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    def verify_password(self, password: str, password_hash: str) -> bool:
        return hashlib.sha256(password.encode()).hexdigest() == password_hash

    def generate_token(self, user_id: str, role: str) -> str:
        token = secrets.token_urlsafe(32)
        self.active_tokens[token] = {
            "user_id": user_id,
            "role": role,
            "created_at": datetime.utcnow().isoformat() + "Z"
        }
        return token

    def validate_token(self, token: str) -> Optional[Dict]:
        return self.active_tokens.get(token)

    def revoke_token(self, token: str) -> bool:
        if token in self.active_tokens:
            del self.active_tokens[token]
            return True
        return False

    def revoke_all_user_tokens(self, user_id: str) -> int:
        tokens_to_revoke = [t for t, data in self.active_tokens.items() if data.get("user_id") == user_id]
        for token in tokens_to_revoke:
            del self.active_tokens[token]
        return len(tokens_to_revoke)

_auth_manager: Optional[AuthManager] = None

def get_auth_manager() -> AuthManager:
    global _auth_manager
    if _auth_manager is None:
        from services.storage import get_storage
        _auth_manager = AuthManager(get_storage())
    return _auth_manager
