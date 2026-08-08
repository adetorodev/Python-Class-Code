import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_phase4_features(client):
    client.post(
        "/register",
        json={"name": "Zoe", "email": "zoe@example.com", "password": "Password123!"},
    )
    login_response = client.post(
        "/login",
        json={"email": "zoe@example.com", "password": "Password123!"},
    )
    token = login_response.cookies.get("session_token")

    client.post(
        "/businesses",
        json={"business_name": "Zoe Co", "currency": "USD"},
        cookies={"session_token": token},
    )
    client.post(
        "/customers",
        json={"name": "Chris", "email": "chris@example.com"},
        cookies={"session_token": token},
    )
    receipt_response = client.post(
        "/receipts",
        json={
            "business_id": 1,
            "customer_id": 1,
            "payment_method": "Cash",
            "currency": "USD",
            "items": [{"description": "Design", "quantity": 1, "price": 120.0}],
        },
        cookies={"session_token": token},
    )
    assert receipt_response.status_code == 201
    receipt_id = receipt_response.json()["id"]

    settings_response = client.post(
        "/settings",
        data={"theme": "minimal", "default_currency": "EUR", "display_name": "Zoe"},
        cookies={"session_token": token},
    )
    assert settings_response.status_code == 303

    email_response = client.post(
        f"/receipts/{receipt_id}/email",
        data={"recipient": "chris@example.com"},
        cookies={"session_token": token},
    )
    assert email_response.status_code == 200
    assert "queued" in email_response.text.lower()

    analytics_response = client.get("/analytics", cookies={"session_token": token})
    assert analytics_response.status_code == 200
    assert "Analytics" in analytics_response.text
