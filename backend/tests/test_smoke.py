from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"

def test_register_and_login():
    import uuid
    email = f"{uuid.uuid4().hex}@example.com"
    registered = client.post("/api/auth/register", json={
        "name": "Test User", "email": email, "password": "StrongPass123"
    })
    assert registered.status_code == 201
    logged_in = client.post("/api/auth/login", json={
        "email": email, "password": "StrongPass123"
    })
    assert logged_in.status_code == 200
    assert "access_token" in logged_in.json()
