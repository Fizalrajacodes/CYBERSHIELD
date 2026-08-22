"""
ML Model Training Script for CyberShield
Trains a TF-IDF + Logistic Regression baseline model on scam detection dataset.
"""
import json
import joblib
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

PROJECT_ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
DATASET_PATH = os.path.abspath(os.path.join(PROJECT_ROOT, "dataset", "sample_scam_messages.json"))
MODEL_PATH = os.path.abspath(os.path.join(PROJECT_ROOT, "model", "scam_classifier.pkl"))

def load_dataset():
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    texts = [item["text"] for item in data]
    labels = [item["label"] for item in data]
    return texts, labels

def train_model():
    texts, labels = load_dataset()
    print(f"Dataset loaded: {len(texts)} examples")
    print(f"Scam: {sum(1 for l in labels if l == 'scam')}")
    print(f"Safe: {sum(1 for l in labels if l == 'safe')}")
    X_train, X_test, y_train, y_test = train_test_split(texts, labels, test_size=0.2, random_state=42, stratify=labels)
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(max_features=5000, ngram_range=(1, 2), stop_words="english")),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced"))
    ])
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    print(f"\nAccuracy: {accuracy_score(y_test, y_pred):.2f}")
    print(classification_report(y_test, y_pred, zero_division=0))
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")

if __name__ == "__main__":
    train_model()
