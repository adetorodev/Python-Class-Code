import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_receipt_templates_and_pdf_export(client):
    client.post(
        "/register",
        json={"name": "Ada", "email": "ada3@example.com", "password": "Password123!"},
    )
    login_response = client.post(
        "/login",
        json={"email": "ada3@example.com", "password": "Password123!"},
    )
    token = login_response.cookies.get("session_token")

    client.post(
        "/businesses",
        json={"business_name": "Ada Works", "currency": "USD"},
        cookies={"session_token": token},
    )
    client.post(
        "/customers",
        json={"name": "Noah", "email": "noah@example.com"},
        cookies={"session_token": token},
    )

    receipt_response = client.post(
        "/receipts",
        json={
            "business_id": 1,
            "customer_id": 1,
            "payment_method": "Card",
            "currency": "USD",
            "items": [{"description": "Service", "quantity": 1, "price": 80.0}],
        },
        cookies={"session_token": token},
    )
    assert receipt_response.status_code == 201
    receipt_id = receipt_response.json()["id"]

    detail_response = client.get(f"/receipts/{receipt_id}", cookies={"session_token": token})
    assert detail_response.status_code == 200
    assert "Receipt" in detail_response.text

    pdf_response = client.get(f"/receipts/{receipt_id}/pdf", cookies={"session_token": token})
    assert pdf_response.status_code == 200
    assert pdf_response.headers["content-type"].startswith("application/pdf")

    history_response = client.get("/receipts?search=Noah", cookies={"session_token": token})
    assert history_response.status_code == 200
    assert "Noah" in history_response.text
