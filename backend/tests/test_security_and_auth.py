"""Security, Authentication, Token Revocation, and IDOR Isolation tests."""

from datetime import datetime, timedelta, timezone

import pytest

from core.config import Settings
from tests.conftest import register_and_login


def test_auth_lifecycle_refresh_logout_and_password_change(client):
    _, tokens, headers = register_and_login(client, email="auth@example.com")
    assert tokens["access_token"]
    assert tokens["refresh_token"]

    # Profile update persists extended fields & preferences
    upd = client.put(
        "/api/users/me",
        headers=headers,
        json={
            "role": "Senior Lecturer",
            "department": "Computer Science",
            "preferences": {"soundAlerts": False, "theme": "dark"},
        },
    )
    assert upd.status_code == 200
    body = upd.json()
    assert body["role"] == "Senior Lecturer"
    assert body["department"] == "Computer Science"
    assert body["preferences"]["soundAlerts"] is False
    assert body["preferences"]["theme"] == "dark"

    # Refresh token rotation
    ref_res = client.post("/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert ref_res.status_code == 200
    new_tokens = ref_res.json()
    assert new_tokens["access_token"] != tokens["access_token"]

    # Reusing rotated refresh token must fail
    reuse_res = client.post("/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert reuse_res.status_code == 401

    # Change password
    new_headers = {"Authorization": f"Bearer {new_tokens['access_token']}"}
    cp_res = client.put(
        "/auth/change-password",
        headers=new_headers,
        json={"current_password": "SecurePass123!", "new_password": "NewPassword456!"},
    )
    assert cp_res.status_code == 200

    # Logout revokes the access token immediately
    logout_res = client.post("/auth/logout", headers=new_headers, json={})
    assert logout_res.status_code == 200

    after_logout = client.get("/api/users/me", headers=new_headers)
    assert after_logout.status_code == 401


def test_idor_messages_chatbot_users_cache_and_reminders(client):
    user_a, _, headers_a = register_and_login(client, email="alice@example.com", name="Alice")
    user_b, _, headers_b = register_and_login(client, email="bob@example.com", name="Bob")

    # Alice creates a private message and a chatbot conversation
    msg_res = client.post(
        "/api/messages/",
        headers=headers_a,
        json={"threadId": "private_thread", "content": "Alice secret", "dName": "user"},
    )
    assert msg_res.status_code == 201
    msg_id = msg_res.json()["id"]

    chat_res = client.post(
        "/api/chatbot/messages",
        headers=headers_a,
        json={"content": "Xin chào"},
    )
    assert chat_res.status_code == 200

    # Bob CANNOT read, update, delete, or list Alice's messages or chatbot thread
    assert client.get(f"/api/messages/{msg_id}", headers=headers_b).status_code == 404
    assert (
        client.put(
            f"/api/messages/{msg_id}",
            headers=headers_b,
            json={"content": "Tampered"},
        ).status_code
        == 404
    )
    assert client.delete(f"/api/messages/{msg_id}", headers=headers_b).status_code == 404
    assert client.get("/api/messages/", headers=headers_b).json() == []
    assert (
        client.get(
            f"/api/messages/thread/chatbot_user_{user_a['id']}", headers=headers_b
        ).json()
        == []
    )

    # Regular user CANNOT list all users
    assert client.get("/api/users/", headers=headers_b).status_code == 403

    # Regular user CANNOT clear cache; valid X-Internal-API-Key CAN
    assert client.delete("/info/clear-cache/any_key", headers=headers_b).status_code == 403
    assert (
        client.delete(
            "/info/clear-cache/any_key",
            headers={"X-Internal-API-Key": "test-internal-api-key-secret"},
        ).status_code
        == 200
    )

    # Bob CANNOT trigger reminders for Alice's owner_id
    now = datetime.now(timezone.utc)
    rem_res = client.post(
        "/reminder/process",
        headers=headers_b,
        json={
            "title": "Class",
            "owner_id": user_a["id"],
            "start_time": (now + timedelta(minutes=10)).isoformat(),
        },
    )
    assert rem_res.status_code == 403

    # Bob CANNOT attach Alice's event_id to Bob's notification
    ev_res = client.post(
        "/api/calendar/events",
        headers=headers_a,
        json={
            "title": "Alice Lecture",
            "start_time": (now + timedelta(hours=2)).isoformat(),
            "end_time": (now + timedelta(hours=3)).isoformat(),
        },
    )
    assert ev_res.status_code == 200
    alice_event_id = ev_res.json()["id"]

    notif_res = client.post(
        "/api/notifications/",
        headers=headers_b,
        json={
            "notification_type": "event",
            "title": "Spoof",
            "message": "Linking Alice event",
            "user_id": user_b["id"],
            "event_id": alice_event_id,
        },
    )
    assert notif_res.status_code == 403


def test_production_secret_guard_rejects_default_keys():
    s = Settings()
    s.ENVIRONMENT = "production"
    s.SECRET_KEY = "your_secret_key"
    with pytest.raises(RuntimeError):
        s.validate_security()
