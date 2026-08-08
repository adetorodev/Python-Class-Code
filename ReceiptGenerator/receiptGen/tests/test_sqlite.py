import os
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    os.remove("receiptgen.db") if os.path.exists("receiptgen.db") else None
    return TestClient(app)


def test_sqlite_persistence(client):
    register_response = client.post(
        "/register",
        json={"name": "Sqlite User", "email": "sqlite@example.com", "password": "Password123!"},
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/login",
        json={"email": "sqlite@example.com", "password": "Password123!"},
    )
    assert login_response.status_code == 200

    business_response = client.post(
        "/businesses",
        json={"business_name": "SQLite Labs", "currency": "USD"},
        cookies={"session_token": login_response.cookies.get("session_token")},
    )
    assert business_response.status_code == 201

    new_client = TestClient(app)
    login_again = new_client.post(
        "/login",
        json={"email": "sqlite@example.com", "password": "Password123!"},
    )
    assert login_again.status_code == 200

    businesses_response = new_client.get(
        "/businesses",
        cookies={"session_token": login_again.cookies.get("session_token")},
    )
    assert businesses_response.status_code == 200
    assert "SQLite Labs" in businesses_response.text
