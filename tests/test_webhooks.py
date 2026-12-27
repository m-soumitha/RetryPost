from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_register_webhook():
    response = client.post(
        "/webhooks/register",
        json={
            "name": "Test Webhook",
            "url": "https://example.com/webhook",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Test Webhook"
    assert data["url"] == "https://example.com/webhook"
    assert data["is_active"] is True
    assert "id" in data
    assert "created_at" in data
    assert "secret" not in data


def test_register_webhook_invalid_url():
    response = client.post(
        "/webhooks/register",
        json={
            "name": "Invalid Webhook",
            "url": "http://localhost:8000/webhook",
        },
    )

    assert response.status_code == 400