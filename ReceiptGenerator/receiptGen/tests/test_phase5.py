import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_phase5_features(client):
    client.post(
        "/register",
        json={"name": "Nina", "email": "nina@example.com", "password": "Password123!"},
    )
    login_response = client.post(
        "/login",
        json={"email": "nina@example.com", "password": "Password123!"},
    )
    token = login_response.cookies.get("session_token")

    client.post(
        "/businesses",
        json={"business_name": "Northwind", "currency": "USD"},
        cookies={"session_token": token},
    )
    client.post(
        "/businesses",
        json={"business_name": "Southwind", "currency": "EUR"},
        cookies={"session_token": token},
    )

    manifest_response = client.get("/manifest.json")
    assert manifest_response.status_code == 200
    assert "name" in manifest_response.json()

    api_response = client.get("/api/businesses", cookies={"session_token": token})
    assert api_response.status_code == 200
    assert api_response.json()[0]["business_name"]

    role_response = client.post(
        "/roles",
        json={"email": "nina@example.com", "role": "owner"},
        cookies={"session_token": token},
    )
    assert role_response.status_code == 200

    access_response = client.get("/api/receipts", cookies={"session_token": token})
    assert access_response.status_code == 200
