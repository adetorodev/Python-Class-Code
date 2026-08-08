import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_customer_and_receipt_workflow(client):
    client.post(
        "/register",
        json={
            "name": "Linus Torvalds",
            "email": "linus@example.com",
            "password": "Password123!",
        },
    )
    login_response = client.post(
        "/login",
        json={"email": "linus@example.com", "password": "Password123!"},
    )
    token = login_response.cookies.get("session_token")

    business_response = client.post(
        "/businesses",
        json={
            "business_name": "Linux Labs",
            "address": "2 Kernel Road",
            "email": "sales@linuxlabs.com",
            "phone": "+2347000000000",
            "website": "https://linuxlabs.com",
            "tax_number": "TAX-002",
            "currency": "USD",
        },
        cookies={"session_token": token},
    )
    assert business_response.status_code == 201

    customer_response = client.post(
        "/customers",
        json={
            "name": "Maya Patel",
            "email": "maya@example.com",
            "phone": "+2348000000001",
            "address": "12 Market Street",
        },
        cookies={"session_token": token},
    )
    assert customer_response.status_code == 201
    customer_payload = customer_response.json()
    assert customer_payload["name"] == "Maya Patel"

    receipt_response = client.post(
        "/receipts",
        json={
            "business_id": 1,
            "customer_id": 1,
            "payment_method": "Bank Transfer",
            "currency": "USD",
            "items": [
                {"description": "Consulting", "quantity": 2, "price": 50.0},
                {"description": "Support", "quantity": 1, "price": 25.0},
            ],
        },
        cookies={"session_token": token},
    )
    assert receipt_response.status_code == 201
    receipt_payload = receipt_response.json()
    assert receipt_payload["receipt_number"].startswith("REC-")
    assert receipt_payload["total"] == 125.0

    history_response = client.get("/receipts", cookies={"session_token": token})
    assert history_response.status_code == 200
    assert "REC-" in history_response.text
