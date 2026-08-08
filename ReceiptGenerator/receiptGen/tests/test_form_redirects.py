import os
import pytest
from fastapi.testclient import TestClient

from app import main as main_module


@pytest.fixture
def client():
    if os.path.exists(main_module.DB_PATH):
        os.remove(main_module.DB_PATH)
    main_module.init_db()
    return TestClient(main_module.app)


def test_dashboard_contains_generate_receipt_link(client):
    register_response = client.post(
        "/register",
        data={"name": "Jane Doe", "email": "jane@example.com", "password": "Password123!"},
        follow_redirects=False,
    )
    assert register_response.status_code == 303

    dashboard_response = client.get("/dashboard", cookies=register_response.cookies)
    assert dashboard_response.status_code == 200
    assert "Generate receipt" in dashboard_response.text


def test_browser_form_posts_redirect(client):
    register_response = client.post(
        "/register",
        data={"name": "Jane Doe", "email": "jane@example.com", "password": "Password123!"},
        follow_redirects=False,
    )
    assert register_response.status_code == 303
    assert register_response.headers["location"] == "/dashboard"

    login_response = client.post(
        "/login",
        data={"email": "jane@example.com", "password": "Password123!"},
        follow_redirects=False,
    )
    assert login_response.status_code == 303
    assert login_response.headers["location"] == "/dashboard"

    business_response = client.post(
        "/businesses",
        data={
            "business_name": "Jane Co.",
            "address": "1 Main St",
            "email": "hello@janeco.com",
            "phone": "1234567890",
            "website": "",
            "tax_number": "",
            "currency": "USD",
        },
        cookies=login_response.cookies,
        follow_redirects=False,
    )
    assert business_response.status_code == 303
    assert business_response.headers["location"] == "/businesses"

    customer_response = client.post(
        "/customers",
        data={"name": "John Doe", "email": "john@example.com", "phone": "555-0100", "address": "2 Side St"},
        cookies=login_response.cookies,
        follow_redirects=False,
    )
    assert customer_response.status_code == 303
    assert customer_response.headers["location"] == "/customers"
