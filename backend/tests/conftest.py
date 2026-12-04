import uuid

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


@pytest.fixture
def new_user(client):
    """Returns a function that registers a fresh user and gives back auth headers."""

    def _make():
        email = f"user-{uuid.uuid4().hex[:8]}@example.com"
        password = "correct-horse-battery"
        assert client.post("/auth/register", json={"email": email, "password": password}).status_code == 201
        r = client.post("/auth/login", data={"username": email, "password": password})
        return {"Authorization": f"Bearer {r.json()['access_token']}"}

    return _make
