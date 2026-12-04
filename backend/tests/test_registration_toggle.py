import uuid

from app.config import settings


def test_registration_can_be_disabled(client, monkeypatch):
    monkeypatch.setattr(settings, "allow_registration", False)
    email = f"user-{uuid.uuid4().hex[:8]}@example.com"
    r = client.post("/auth/register", json={"email": email, "password": "correct-horse-battery"})
    assert r.status_code == 403
    assert "disabled" in r.json()["detail"]


def test_registration_enabled_by_default(client):
    assert settings.allow_registration is True
