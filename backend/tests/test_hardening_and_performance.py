"""Comprehensive hardening, security, timezone, contract, and query-scaling tests."""

from contextlib import contextmanager
from datetime import timedelta

import pytest
from sqlalchemy import event

from cache.redis_client import get_cache, incr_with_ttl, set_cache
from core.scheduler import process_due_reminders_and_notifications
from core.security import create_access_token
from database.session import engine
from tests.conftest import register_and_login
from utils.datetime_utils import utc_now


@contextmanager
def count_sql_queries():
    queries = []

    def _before_cursor_execute(_conn, _cursor, statement, _parameters, _context, _executemany):
        queries.append(statement)

    event.listen(engine, "before_cursor_execute", _before_cursor_execute)
    try:
        yield queries
    finally:
        event.remove(engine, "before_cursor_execute", _before_cursor_execute)


@pytest.mark.parametrize(
    "method,path",
    [
        ("GET", "/api/users/me"),
        ("GET", "/api/documents/"),
        ("GET", "/api/documents/folders/"),
        ("GET", "/api/folders/contents"),
        ("GET", "/api/calendar/events"),
        ("GET", "/api/templates/"),
        ("GET", "/api/notifications/"),
        ("GET", "/api/stats/"),
        ("GET", "/api/stats/health"),
        ("GET", "/api/messages/"),
        ("GET", "/api/chatbot/history"),
        ("GET", "/api/support/tickets"),
        ("DELETE", "/api/trash/empty"),
    ],
)
def test_protected_routes_reject_unauthenticated_requests(client, method, path):
    res = client.request(method, path)
    assert res.status_code in (401, 403), f"{method} {path} returned {res.status_code}"


def test_download_sanitizes_content_type_sets_nosniff_and_blocks_status_mass_assignment(client):
    _, _, headers = register_and_login(client, email="xss_dl@example.com")

    # Upload a .txt file with spoofed text/html Content-Type
    up = client.post(
        "/api/documents/upload?auto_process=false",
        headers=headers,
        files={
            "file": (
                "..\\..\\evil.txt",
                b"<script>alert(1)</script>",
                "text/html",
            )
        },
    )
    assert up.status_code == 200
    doc = up.json()
    assert doc["original_name"] == "evil.txt"
    assert doc["file_type"].startswith("text/plain")

    # Download must serve server-derived Content-Type + X-Content-Type-Options: nosniff
    dl = client.get(f"/api/documents/{doc['id']}/download", headers=headers)
    assert dl.status_code == 200
    assert dl.headers["content-type"].startswith("text/plain")
    assert dl.headers.get("x-content-type-options") == "nosniff"
    assert "attachment" in dl.headers.get("content-disposition", "").lower()

    # Forbidden extension rename must be rejected
    bad_rename = client.put(
        f"/api/documents/{doc['id']}",
        headers=headers,
        json={"original_name": "payload.html"},
    )
    assert bad_rename.status_code == 400

    # Mass-assignment of status via PUT must be ignored (status stays 'uploaded')
    mass_assign = client.put(
        f"/api/documents/{doc['id']}",
        headers=headers,
        json={"original_name": "safe_notes", "status": "deleted"},
    )
    assert mass_assign.status_code == 200
    updated = mass_assign.json()
    assert updated["original_name"] == "safe_notes.txt"
    assert updated["status"] == "uploaded"


def test_webp_image_filtering_and_whitespace_validation(client):
    _, _, headers = register_and_login(client, email="webp@example.com")

    # Valid RIFF....WEBP header
    webp_bytes = b"RIFF\x1a\x00\x00\x00WEBPVP8 " + b"\x00" * 16
    up = client.post(
        "/api/documents/upload?auto_process=false",
        headers=headers,
        files={"file": ("diagram.webp", webp_bytes, "image/webp")},
    )
    assert up.status_code == 200

    contents = client.get("/api/folders/contents?filter_by=image", headers=headers)
    assert contents.status_code == 200
    assert contents.json()["total"] == 1
    assert contents.json()["items"][0]["file_type"] == "IMAGE"

    # Whitespace-only payloads must be rejected with 422
    assert (
        client.post(
            "/api/support/tickets",
            headers=headers,
            json={"subject": "   ", "message": "        "},
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/documents/folders/",
            headers=headers,
            json={"name": "    "},
        ).status_code
        == 422
    )
    assert (
        client.put(
            "/api/users/me",
            headers=headers,
            json={"role": "Admin"},
        ).status_code
        == 422
    )
    assert (
        client.put(
            "/api/users/me",
            headers=headers,
            json={"preferences": {"unknownKey": True}},
        ).status_code
        == 422
    )


def test_utc_aware_serialization_and_scheduler_idempotency(client):
    _, _, headers = register_and_login(client, email="tz_sched@example.com")
    now = utc_now()

    ev_res = client.post(
        "/api/calendar/events",
        headers=headers,
        json={
            "title": "Upcoming Quiz",
            "start_time": (now + timedelta(minutes=5)).isoformat(),
            "end_time": (now + timedelta(minutes=45)).isoformat(),
            "reminder_minutes": 15,
        },
    )
    assert ev_res.status_code == 200
    ev = ev_res.json()
    # Serialized datetimes must carry explicit UTC timezone indicator (+00:00 or Z)
    assert ev["start_time"].endswith("Z") or ev["start_time"].endswith("+00:00")
    assert ev["created_at"].endswith("Z") or ev["created_at"].endswith("+00:00")

    # First scheduler sweep creates exactly 1 notification; second sweep is idempotent (0)
    first_count = process_due_reminders_and_notifications()
    second_count = process_due_reminders_and_notifications()
    assert first_count == 1
    assert second_count == 0

    notifs = client.get("/api/notifications/", headers=headers).json()
    assert notifs["total"] == 1
    assert notifs["notifications"][0]["event_id"] == ev["id"]


def test_folder_contents_constant_query_scaling_no_n_plus_one(client):
    _, _, headers = register_and_login(client, email="perf@example.com")

    for i in range(5):
        f_res = client.post(
            "/api/documents/folders/",
            headers=headers,
            json={"name": f"Module {i}"},
        )
        assert f_res.status_code == 200
        fid = f_res.json()["folder"]["id"]
        up = client.post(
            f"/api/documents/upload?folder_id={fid}&auto_process=false",
            headers=headers,
            files={"file": (f"note_{i}.txt", b"Sample lecture notes", "text/plain")},
        )
        assert up.status_code == 200

    with count_sql_queries() as q_small:
        r1 = client.get("/api/folders/contents", headers=headers)
        assert r1.status_code == 200

    for i in range(5, 15):
        f_res = client.post(
            "/api/documents/folders/",
            headers=headers,
            json={"name": f"Module {i}"},
        )
        assert f_res.status_code == 200
        fid = f_res.json()["folder"]["id"]
        up = client.post(
            f"/api/documents/upload?folder_id={fid}&auto_process=false",
            headers=headers,
            files={"file": (f"note_{i}.txt", b"Sample lecture notes", "text/plain")},
        )
        assert up.status_code == 200

    with count_sql_queries() as q_large:
        r2 = client.get("/api/folders/contents", headers=headers)
        assert r2.status_code == 200

    # Query count must stay constant regardless of folder/document count (no N+1)
    assert len(q_large) == len(q_small)
    assert len(q_large) <= 10


def test_async_document_processing_completes_without_deadlock(client):
    """CRIT-01: POST /api/documents/{id}/process?async_mode=true must extract and reach status='ready'."""
    _, _, headers = register_and_login(client, email="async_doc@example.com")
    up = client.post(
        "/api/documents/upload?auto_process=false",
        headers=headers,
        files={"file": ("syllabus.txt", b"Algorithms and Data Structures syllabus", "text/plain")},
    )
    assert up.status_code == 200
    doc_id = up.json()["id"]

    res = client.post(f"/api/documents/{doc_id}/process?async_mode=true", headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "processing"

    # Starlette TestClient runs BackgroundTasks synchronously before returning
    fetched = client.get(f"/api/documents/{doc_id}", headers=headers)
    assert fetched.status_code == 200
    assert fetched.json()["status"] == "ready"
    assert fetched.json()["has_extracted_text"] is True


def test_update_endpoints_reject_explicit_null_on_required_fields(client):
    """CRIT-02: Explicit JSON null on NOT NULL columns must return 422 instead of 409 IntegrityError."""
    _, _, headers = register_and_login(client, email="null_guard@example.com")
    now = utc_now()

    doc = client.post(
        "/api/documents/upload?auto_process=false",
        headers=headers,
        files={"file": ("notes.txt", b"hello", "text/plain")},
    ).json()
    folder = client.post(
        "/api/documents/folders/",
        headers=headers,
        json={"name": "Week 1"},
    ).json()["folder"]
    ev = client.post(
        "/api/calendar/events",
        headers=headers,
        json={
            "title": "Lecture 1",
            "start_time": (now + timedelta(hours=1)).isoformat(),
            "end_time": (now + timedelta(hours=2)).isoformat(),
        },
    ).json()
    tpl = client.post(
        "/api/templates/",
        headers=headers,
        json={"name": "Welcome", "content": "Hi {{name}}", "category": "greeting"},
    ).json()

    assert client.put(f"/api/documents/{doc['id']}", headers=headers, json={"original_name": None}).status_code == 422
    assert client.put(f"/api/documents/folders/{folder['id']}", headers=headers, json={"name": None}).status_code == 422
    assert client.put(f"/api/calendar/events/{ev['id']}", headers=headers, json={"title": None}).status_code == 422
    assert client.put(f"/api/calendar/events/{ev['id']}", headers=headers, json={"start_time": None}).status_code == 422
    assert client.put(f"/api/templates/{tpl['id']}", headers=headers, json={"name": None}).status_code == 422
    assert client.put("/api/users/me", headers=headers, json={"name": None}).status_code == 422
    assert client.put("/api/users/me", headers=headers, json={"preferences": None}).status_code == 422


def test_jwt_missing_or_malformed_token_version_is_rejected(client):
    """HIGH-01: Access tokens missing or carrying invalid 'tv' claim must be rejected with 401."""
    user, _, _ = register_and_login(client, email="tv_guard@example.com")
    token_no_tv = create_access_token({"sub": str(user["id"])})
    token_bad_tv = create_access_token({"sub": str(user["id"]), "tv": "not-an-int"})

    assert client.get("/api/users/me", headers={"Authorization": f"Bearer {token_no_tv}"}).status_code == 401
    assert client.get("/api/users/me", headers={"Authorization": f"Bearer {token_bad_tv}"}).status_code == 401


def test_template_render_prevents_second_order_injection(client):
    """MED-04: Variable values containing {{other}} must not be re-expanded in a second pass."""
    _, _, headers = register_and_login(client, email="tpl_sec@example.com")
    tpl = client.post(
        "/api/templates/",
        headers=headers,
        json={"name": "Render Test", "content": "{{a}} - {{b}}", "category": "general"},
    ).json()

    preview = client.post(
        f"/api/templates/{tpl['id']}/preview",
        headers=headers,
        json={"sample_data": {"a": "{{b}}", "b": "SECRET"}},
    )
    assert preview.status_code == 200
    assert preview.json()["rendered_content"] == "{{b}} - SECRET"


def test_fallback_cache_isolates_revoked_jti_from_rate_limit_eviction():
    """HIGH-04: Rate-limit key flooding must never evict revoked_jti:* denylist entries."""
    jti_key = "revoked_jti:test-isolated-jti"
    assert set_cache(jti_key, True, ttl=300) is True
    for idx in range(2100):
        incr_with_ttl(f"rate_limit:flood:{idx}", ttl=60)
    assert get_cache(jti_key) is True


def test_reminder_batch_send_constant_queries_no_n_plus_one(client):
    """HIGH-05: Sending multiple title-based reminders must not issue N+1 SQL queries."""
    user, _, headers = register_and_login(client, email="rem_batch@example.com")
    now = utc_now()
    items = []
    for i in range(6):
        start_iso = (now + timedelta(hours=2 + i)).isoformat()
        end_iso = (now + timedelta(hours=3 + i)).isoformat()
        ev = client.post(
            "/api/calendar/events",
            headers=headers,
            json={"title": f"Class {i}", "start_time": start_iso, "end_time": end_iso},
        )
        assert ev.status_code == 200
        items.append(
            {
                "owner_id": user["id"],
                "title": f"Class {i}",
                "start_time": ev.json()["start_time"],
                "description": f"Reminder {i}",
            }
        )

    with count_sql_queries() as queries:
        res = client.post("/reminder/send_reminder", headers=headers, json=items)
        assert res.status_code == 200
        body = res.json()
        assert body["count"] == len(items)
        assert all(item["success"] for item in body["results"])
    assert len(queries) <= 15


def test_event_defaults_event_type_and_stats_counts_ongoing_multiday_events(client):
    """MED-02 & MED-05: Default event_type='other' and events_today includes ongoing multi-day events."""
    _, _, headers = register_and_login(client, email="ev_stats@example.com")
    now = utc_now()
    res = client.post(
        "/api/calendar/events",
        headers=headers,
        json={
            "title": "Multi-Day Workshop",
            "start_time": (now - timedelta(days=1)).isoformat(),
            "end_time": (now + timedelta(days=1)).isoformat(),
        },
    )
    assert res.status_code == 200
    assert res.json()["event_type"] == "other"

    today_list = client.get("/api/calendar/events/today", headers=headers).json()
    stats = client.get("/api/stats/", headers=headers).json()
    assert isinstance(today_list, list)
    assert len(today_list) == 1
    assert stats["events_today"] == 1


def test_revoked_jti_in_security_fallback_survives_redis_reconnect(monkeypatch):
    """HIGH-01: Revoked JTI cached during Redis outage remains revoked after Redis reconnects."""
    from cache import redis_client

    jti_key = "revoked_jti:reconnect-survival-jti"
    assert redis_client.set_cache(jti_key, True, ttl=300) is True

    class _EmptyFakeRedis:
        def get(self, _key):
            return None

    monkeypatch.setattr(redis_client._manager, "get_client", lambda _key="": _EmptyFakeRedis())
    assert redis_client.get_cache(jti_key) is True


def test_validation_error_strips_sensitive_input_and_blocks_reserved_composite_roles(client):
    """MED-01 & MED-04: 422 responses must not echo passwords; reserved composite roles rejected."""
    secret_pw = "   "
    reg = client.post(
        "/auth/create",
        json={"name": "Bad Pw", "email": "pw_echo@example.com", "password": secret_pw},
    )
    assert reg.status_code == 422
    body = reg.json()
    details = body.get("detail", [])
    assert body.get("code") == "VALIDATION_ERROR"
    assert isinstance(details, list) and len(details) > 0
    assert all("input" not in err for err in details if isinstance(err, dict))

    _, _, headers = register_and_login(client, email="role_guard@example.com")
    for forbidden in ("Super Admin", "System Administrator", "ROOT user"):
        res = client.put("/api/users/me", headers=headers, json={"role": forbidden})
        assert res.status_code == 422, f"Expected 422 for role={forbidden!r}, got {res.status_code}"


def test_invalid_bearer_on_reminder_returns_401_not_403(client):
    """MED-03: Expired/invalid Bearer header on internal-or-auth endpoint returns 401."""
    res = client.post(
        "/reminder/process",
        headers={"Authorization": "Bearer invalid.jwt.token"},
        json={"title": "Auth Check", "start_time": utc_now().isoformat()},
    )
    assert res.status_code == 401


def test_cross_tenant_folder_filter_on_documents_is_forbidden(client):
    """H2: Listing documents filtered by another user's folder_id must return 403."""
    _, _, headers_a = register_and_login(client, email="owner_a@example.com")
    _, _, headers_b = register_and_login(client, email="owner_b@example.com")

    folder_a = client.post(
        "/api/documents/folders/",
        headers=headers_a,
        json={"name": "Private Folder A"},
    )
    assert folder_a.status_code == 200
    folder_a_id = folder_a.json()["folder"]["id"]

    res = client.get(f"/api/documents/?folder_id={folder_a_id}", headers=headers_b)
    assert res.status_code == 403


def test_chatbot_fallback_does_not_disclose_env_var_names(client):
    """M4: Chatbot fallback reply must never leak GEMINI_API_KEY, OPENAI_API_KEY, or .env."""
    _, _, headers = register_and_login(client, email="chat_safe@example.com")
    res = client.post(
        "/api/chatbot/messages",
        headers=headers,
        json={"content": "Hello assistant"},
    )
    assert res.status_code == 200
    reply = res.json()["assistant_message"]["content"]
    for forbidden in ("GEMINI_API_KEY", "OPENAI_API_KEY", ".env"):
        assert forbidden not in reply


def test_observability_request_id_and_health_probes(client):
    """Verify X-Request-ID propagation, error code/request_id envelope, and /health/live + /health/ready."""
    live = client.get("/health/live", headers={"X-Request-ID": "trace-live-123"})
    assert live.status_code == 200
    assert live.json()["status"] == "alive"
    assert live.headers.get("x-request-id") == "trace-live-123"

    ready = client.get("/health/ready")
    assert ready.status_code == 200
    assert ready.json()["status"] == "ready"
    assert ready.headers.get("x-request-id")

    err = client.get("/api/users/me", headers={"X-Request-ID": "trace-unauth-456"})
    assert err.status_code == 401
    err_body = err.json()
    assert err_body.get("request_id") == "trace-unauth-456"
    assert "code" in err_body


def test_tomorrow_midnight_event_excluded_from_today_events_and_stats(client):
    """H8: Half-open UTC day bounds exclude events starting at 00:00:00 tomorrow."""
    from utils.datetime_utils import utc_day_bounds

    _, _, headers = register_and_login(client, email="midnight_bounds@example.com")
    _, tomorrow_start = utc_day_bounds()

    ev = client.post(
        "/api/calendar/events",
        headers=headers,
        json={
            "title": "Tomorrow Midnight Kickoff",
            "start_time": tomorrow_start.isoformat(),
            "end_time": (tomorrow_start + timedelta(hours=1)).isoformat(),
        },
    )
    assert ev.status_code == 200

    today_list = client.get("/api/calendar/events/today", headers=headers).json()
    stats = client.get("/api/stats/", headers=headers).json()
    assert today_list == []
    assert stats["events_today"] == 0
