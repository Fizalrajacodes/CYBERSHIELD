import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

class TestAPIEndpoints:
    def test_health_endpoint(self, client):
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "healthy"

    def test_api_root(self, client):
        response = client.get("/api/")
        assert response.status_code == 200
        data = response.get_json()
        assert "endpoints" in data

    def test_analyze_text_valid(self, client):
        response = client.post("/api/analyze/text", json={"text": "Your bank account will be blocked. Tell me the OTP immediately."})
        assert response.status_code == 200
        data = response.get_json()
        assert "verdict" in data
        assert "risk_score" in data

    def test_analyze_text_empty(self, client):
        response = client.post("/api/analyze/text", json={"text": ""})
        assert response.status_code == 400

    def test_analyze_text_missing_field(self, client):
        response = client.post("/api/analyze/text", json={})
        assert response.status_code == 400

    def test_analyze_url_valid(self, client):
        response = client.post("/api/analyze/url", json={"url": "https://google.com"})
        assert response.status_code == 200
        data = response.get_json()
        assert "verdict" in data

    def test_analyze_url_empty(self, client):
        response = client.post("/api/analyze/url", json={"url": ""})
        assert response.status_code == 400

    def test_demo_examples(self, client):
        response = client.get("/api/demo/examples")
        assert response.status_code == 200
        data = response.get_json()
        assert "examples" in data
        assert len(data["examples"]) > 0

    def test_auth_register(self, client):
        response = client.post("/api/auth/register", json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpass123"
        })
        assert response.status_code == 201
        data = response.get_json()
        assert "token" in data

    def test_auth_login(self, client):
        client.post("/api/auth/register", json={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "loginpass123"
        })
        response = client.post("/api/auth/login", json={
            "email": "login@example.com",
            "password": "loginpass123"
        })
        assert response.status_code == 200
        data = response.get_json()
        assert "token" in data
