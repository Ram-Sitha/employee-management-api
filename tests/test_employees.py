from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

TOKEN = None


def get_token():
    response = client.post(
        "/api/employees/token",
        data={"username": "admin", "password": "admin123"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def test_create_employee():
    global TOKEN
    TOKEN = get_token()

    response = client.post(
        "/api/employees/",
        json={
            "name": "Test User",
            "email": "testuser1@example.com",
            "department": "IT",
            "role": "Tester",
        },
        headers={"Authorization": f"Bearer {TOKEN}"},
    )
    assert response.status_code == 201


def test_duplicate_email():
    response = client.post(
        "/api/employees/",
        json={
            "name": "Test User",
            "email": "testuser1@example.com",
            "department": "IT",
            "role": "Tester",
        },
        headers={"Authorization": f"Bearer {TOKEN}"},
    )
    assert response.status_code == 400


def test_list_employees():
    response = client.get(
        "/api/employees/",
        headers={"Authorization": f"Bearer {TOKEN}"},
    )
    assert response.status_code == 200


def test_get_employee():
    response = client.get(
        "/api/employees/1",
        headers={"Authorization": f"Bearer {TOKEN}"},
    )
    assert response.status_code in [200, 404]


def test_unauthorized_access():
    response = client.get("/api/employees/")
    assert response.status_code == 401
