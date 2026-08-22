import logging
import uuid
from typing import Optional, Dict, Any, List
from datetime import datetime

logger = logging.getLogger("cybershield.mongodb")

try:
    from pymongo import MongoClient
    from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
    PYMONGO_AVAILABLE = True
except ImportError:
    PYMONGO_AVAILABLE = False
    logger.warning("PyMongo not available.")

class MongoDB:
    def __init__(self, uri: str, db_name: str):
        self.uri = uri
        self.db_name = db_name
        self.client: Optional[Any] = None
        self.db = None

    def connect(self) -> bool:
        try:
            self.client = MongoClient(
                self.uri,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=5000,
                socketTimeoutMS=5000
            )
            self.client.admin.command("ping")
            self.db = self.client[self.db_name]
            logger.info(f"Connected to MongoDB: {self.db_name}")
            return True
        except Exception as e:
            logger.error(f"MongoDB connection failed: {e}")
            return False

    def disconnect(self):
        if self.client:
            self.client.close()

    def get_collection(self, name: str):
        if self.db is None:
            raise RuntimeError("MongoDB not connected")
        return self.db[name]

_mongodb: Optional[MongoDB] = None

def init_mongodb(uri: str, db_name: str) -> Optional[MongoDB]:
    global _mongodb
    if not PYMONGO_AVAILABLE:
        return None
    _mongodb = MongoDB(uri, db_name)
    if _mongodb.connect():
        try:
            _mongodb.db.create_collection("users")
            _mongodb.db["users"].create_index("email", unique=True)
            _mongodb.db["users"].create_index("user_id", unique=True)
        except Exception:
            pass
        return _mongodb
    return None

def get_mongodb() -> Optional[MongoDB]:
    return _mongodb
