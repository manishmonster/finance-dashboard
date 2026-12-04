import uuid

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _new_email() -> str:
    return f"user-{uuid.uuid4().hex[:8]}@example.com"


def test_register_login_and_me():
    email = _new_email()
    password = "correct-horse-battery"

    r = client.post("/auth/register", json={"email": email, "password": password})
    assert r.status_code == 201
    assert r.json()["email"] == email
    assert "password" not in r.json()

    r = client.post("/auth/login", data={"username": email, "password": password})
    assert r.status_code == 200
    token = r.json()["access_token"]

    r = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == email


def test_duplicate_email_rejected():
    email = _new_email()
    body = {"email": email, "password": "correct-horse-battery"}
    assert client.post("/auth/register", json=body).status_code == 201
    assert client.post("/auth/register", json=body).status_code == 409


def test_wrong_password_rejected():
    email = _new_email()
    client.post("/auth/register", json={"email": email, "password": "correct-horse-battery"})
    r = client.post("/auth/login", data={"username": email, "password": "wrong-password"})
    assert r.status_code == 401


def test_me_requires_token():
    assert client.get("/auth/me").status_code == 401
