import logging
import os
from typing import Dict, Any, Optional

logger = logging.getLogger("cybershield.ml")

class MLClassifier:
    def __init__(self):
        self.model = None
        self.model_path = os.path.join(os.path.dirname(__file__), "..", "..", "model", "scam_classifier.pkl")
        self.loaded = False

    def load(self) -> bool:
        try:
            import joblib
            if os.path.exists(self.model_path):
                self.model = joblib.load(self.model_path)
                self.loaded = True
                logger.info(f"ML model loaded from {self.model_path}")
                return True
            else:
                logger.warning(f"Model file not found at {self.model_path}")
                return False
        except Exception as e:
            logger.error(f"Failed to load ML model: {e}")
            return False

    def predict(self, text: str) -> Optional[Dict[str, Any]]:
        if not self.loaded or not self.model:
            return None
        try:
            prediction = self.model.predict([text])[0]
            confidence = max(self.model.predict_proba([text])[0])
            return {
                "prediction": prediction,
                "confidence": round(confidence * 100, 2)
            }
        except Exception as e:
            logger.error(f"ML prediction failed: {e}")
            return None

ml_classifier = MLClassifier()
