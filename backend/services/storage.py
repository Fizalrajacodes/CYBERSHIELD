import logging
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger("cybershield.storage")

class InMemoryStorage:
    def __init__(self):
        self.analyses: Dict[str, Dict] = {}
        self.feedbacks: List[Dict] = []
        self.users: Dict[str, Dict] = {}

    def save_analysis(self, record: Dict) -> str:
        analysis_id = f"CSH-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8]}"
        record["id"] = analysis_id
        self.analyses[analysis_id] = record
        return analysis_id

    def find_analysis(self, analysis_id: str) -> Optional[Dict]:
        return self.analyses.get(analysis_id)

    def save_feedback(self, record: Dict) -> None:
        self.feedbacks.append(record)

    def get_dashboard_stats(self) -> Dict[str, Any]:
        total = len(self.analyses)
        high_risk = sum(1 for a in self.analyses.values() if a.get("risk_level") in ["HIGH", "CRITICAL"])
        categories: Dict[str, int] = {}
        for a in self.analyses.values():
            cat = a.get("category", "unknown")
            categories[cat] = categories.get(cat, 0) + 1
        recent = sorted(self.analyses.values(), key=lambda x: x.get("timestamp", ""), reverse=True)[:10]
        return {
            "total_analyses": total,
            "high_risk_detections": high_risk,
            "categories": categories,
            "recent_analyses": [
                {
                    "id": a.get("id"),
                    "category": a.get("category"),
                    "risk_level": a.get("risk_level"),
                    "risk_score": a.get("risk_score"),
                    "timestamp": a.get("timestamp"),
                    "input_type": a.get("input_type")
                }
                for a in recent
            ],
            "risk_distribution": {
                "critical": sum(1 for a in self.analyses.values() if a.get("risk_level") == "CRITICAL"),
                "high": sum(1 for a in self.analyses.values() if a.get("risk_level") == "HIGH"),
                "medium": sum(1 for a in self.analyses.values() if a.get("risk_level") == "MEDIUM"),
                "low": sum(1 for a in self.analyses.values() if a.get("risk_level") == "LOW")
            },
            "storage_type": "in_memory"
        }

    @property
    def users_collection(self):
        return self

    def insert_one(self, doc):
        user_id = doc.get("user_id")
        if user_id:
            self.users[user_id] = doc
            return True
        return False

    def find_one(self, query):
        if "email" in query:
            for user in self.users.values():
                if user.get("email") == query["email"]:
                    return user
        return None

    @property
    def analyses_collection(self):
        return self

    def count_documents(self, query):
        return len(self.analyses)

class MongoDBStorage:
    def __init__(self, db):
        self.db = db
        self.analyses_collection = db["analyses"]
        self.feedbacks_collection = db["feedbacks"]
        self.users_collection = db.get_collection("users")
        self._ensure_indexes()

    def _ensure_indexes(self):
        try:
            self.analyses_collection.create_index("id", unique=True)
            self.analyses_collection.create_index("timestamp")
            self.analyses_collection.create_index("risk_level")
            self.feedbacks_collection.create_index("analysis_id")
        except Exception as e:
            logger.warning(f"Could not create indexes: {e}")

    def save_analysis(self, record: Dict) -> str:
        analysis_id = f"CSH-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8]}"
        record["id"] = analysis_id
        record["created_at"] = datetime.utcnow()
        try:
            self.analyses_collection.insert_one(record)
        except Exception as e:
            logger.error(f"Failed to save analysis: {e}")
        return analysis_id

    def find_analysis(self, analysis_id: str) -> Optional[Dict]:
        try:
            record = self.analyses_collection.find_one({"id": analysis_id})
            if record:
                record.pop("_id", None)
            return record
        except Exception as e:
            logger.error(f"Failed to find analysis: {e}")
            return None

    def save_feedback(self, record: Dict) -> None:
        try:
            self.feedbacks_collection.insert_one(record)
        except Exception as e:
            logger.error(f"Failed to save feedback: {e}")

    def get_dashboard_stats(self) -> Dict[str, Any]:
        try:
            total = self.analyses_collection.count_documents({})
            high_risk = self.analyses_collection.count_documents({"risk_level": {"$in": ["HIGH", "CRITICAL"]}})
            categories_pipeline = [
                {"$group": {"_id": "$category", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}}
            ]
            categories = {doc["_id"]: doc["count"] for doc in self.analyses_collection.aggregate(categories_pipeline)}
            recent = list(self.analyses_collection.find(
                {},
                {"_id": 0, "id": 1, "category": 1, "risk_level": 1, "risk_score": 1, "timestamp": 1, "input_type": 1}
            ).sort("timestamp", -1).limit(10))
            risk_distribution = {
                "critical": self.analyses_collection.count_documents({"risk_level": "CRITICAL"}),
                "high": self.analyses_collection.count_documents({"risk_level": "HIGH"}),
                "medium": self.analyses_collection.count_documents({"risk_level": "MEDIUM"}),
                "low": self.analyses_collection.count_documents({"risk_level": "LOW"})
            }
            return {
                "total_analyses": total,
                "high_risk_detections": high_risk,
                "categories": categories,
                "recent_analyses": recent,
                "risk_distribution": risk_distribution,
                "storage_type": "mongodb"
            }
        except Exception as e:
            logger.error(f"Failed to get dashboard stats: {e}")
            return {
                "total_analyses": 0,
                "high_risk_detections": 0,
                "categories": {},
                "recent_analyses": [],
                "risk_distribution": {"critical": 0, "high": 0, "medium": 0, "low": 0},
                "storage_type": "mongodb_error"
            }

_storage = None

def get_storage():
    global _storage
    if _storage is not None:
        return _storage
    try:
        from models.mongodb import get_mongodb
        mongo = get_mongodb()
        if mongo and mongo.db is not None:
            _storage = MongoDBStorage(mongo.db)
            logger.info("Using MongoDB storage")
            return _storage
    except Exception as e:
        logger.warning(f"MongoDB not available: {e}")
    _storage = InMemoryStorage()
    logger.info("Using in-memory storage")
    return _storage

def reset_storage():
    global _storage
    _storage = None
