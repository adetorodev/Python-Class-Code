import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_register_and_login_flow(client):
    register_response = client.post(
        "/register",
        json={
            "name": "Ada Lovelace",
            "email": "ada@example.com",
            "password": "Password123!",
        },
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/login",
        json={"email": "ada@example.com", "password": "Password123!"},
    )
    assert login_response.status_code == 200
    assert "session_token" in login_response.headers.get("set-cookie", "")

    dashboard_response = client.get(
        "/dashboard",
        cookies={"session_token": login_response.cookies.get("session_token")},
    )
    assert dashboard_response.status_code == 200
    assert "Dashboard" in dashboard_response.text


def test_business_profile_management(client):
    client.post(
        "/register",
        json={
            "name": "Grace Hopper",
            "email": "grace@example.com",
            "password": "Password123!",
        },
    )
    login_response = client.post(
        "/login",
        json={"email": "grace@example.com", "password": "Password123!"},
    )
    session_token = login_response.cookies.get("session_token")

    create_response = client.post(
        "/businesses",
        json={
            "business_name": "Northwind Labs",
            "address": "1 Innovation Way",
            "email": "hello@northwindlabs.com",
            "phone": "+2348000000000",
            "website": "https://northwindlabs.com",
            "tax_number": "TAX-001",
            "currency": "USD",
        },
        cookies={"session_token": session_token},
    )
    assert create_response.status_code == 201
    payload = create_response.json()
    assert payload["business_name"] == "Northwind Labs"

    list_response = client.get(
        "/businesses",
        cookies={"session_token": session_token},
    )
    assert list_response.status_code == 200
    assert "Northwind Labs" in list_response.text
