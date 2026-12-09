"""Calendar, Templates, Notifications, Stats, Chatbot RAG, Support, and Health tests."""

from datetime import datetime, timedelta, timezone

from tests.conftest import register_and_login


def test_health_endpoint_reports_connected_db(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"
    assert res.json()["database"] == "connected"


def test_calendar_partial_update_and_templates_and_support(client):
    _, _, headers = register_and_login(client, email="teacher@example.com")
    now = datetime.now(timezone.utc)

    ev = client.post(
        "/api/calendar/events",
        headers=headers,
        json={
            "title": "Database Lecture",
            "event_type": "Lecture",
            "start_time": (now + timedelta(hours=3)).isoformat(),
            "end_time": (now + timedelta(hours=4)).isoformat(),
            "is_all_day": False,
            "color": "#0f766e",
        },
    )
    assert ev.status_code == 200
    event_id = ev.json()["id"]
    assert ev.json()["event_type"] == "lecture"

    # Partial update pushing start_time past end_time must return 400 (NOT 500!)
    bad_upd = client.put(
        f"/api/calendar/events/{event_id}",
        headers=headers,
        json={"start_time": (now + timedelta(hours=6)).isoformat()},
    )
    assert bad_upd.status_code == 400

    # Templates CRUD + auto-extracted variables + GET /{id} + preview
    tpl = client.post(
        "/api/templates/",
        headers=headers,
        json={
            "name": "Homework Reminder",
            "category": "homework",
            "content": "Hi {{student}}, submit {{task}} by Friday.",
        },
    )
    assert tpl.status_code == 200
    tpl_data = tpl.json()
    assert tpl_data["variables"] == ["student", "task"]

    get_one = client.get(f"/api/templates/{tpl_data['id']}", headers=headers)
    assert get_one.status_code == 200

    prev = client.post(
        f"/api/templates/{tpl_data['id']}/preview",
        headers=headers,
        json={"sample_data": {"student": "Minh", "task": "Lab 2"}},
    )
    assert prev.status_code == 200
    assert prev.json()["rendered_content"] == "Hi Minh, submit Lab 2 by Friday."

    # Support ticket persistence
    ticket = client.post(
        "/api/support/tickets",
        headers=headers,
        json={
            "subject": "Calendar Sync Question",
            "category": "general",
            "message": "How do I export my weekly lecture schedule?",
        },
    )
    assert ticket.status_code == 201
    tickets = client.get("/api/support/tickets", headers=headers).json()
    assert tickets["total"] == 1


def test_notifications_stats_activity_chart_and_rag_chatbot(client):
    user, _, headers = register_and_login(client, email="rag@example.com")
    now = datetime.now(timezone.utc)

    # Create GENERAL notification — event_status must remain None
    gen = client.post(
        "/api/notifications/",
        headers=headers,
        json={
            "notification_type": "general",
            "title": "System Notice",
            "message": "Maintenance tonight",
            "user_id": user["id"],
            "scheduled_at": (now + timedelta(hours=1)).isoformat(),
        },
    )
    assert gen.status_code == 200
    assert gen.json()["event_status"] is None

    # Mark all read clears unread count across both /notifications/stats and /api/stats/
    assert client.post("/api/notifications/mark-all-read", headers=headers).status_code == 200
    assert client.get("/api/notifications/stats", headers=headers).json()["unread_count"] == 0
    assert client.get("/api/stats/", headers=headers).json()["unread_notifications"] == 0

    # Activity chart endpoint must return 200 with 2 datasets (not 400!)
    act_chart = client.get("/api/stats/chart-data?chart_type=activity&period=week", headers=headers)
    assert act_chart.status_code == 200
    assert len(act_chart.json()["datasets"]) == 2

    # Upload + process a doc, then ask Chatbot about it
    doc = client.post(
        "/api/documents/upload?auto_process=false",
        headers=headers,
        files={
            "file": (
                "neural_nets.txt",
                b"Backpropagation computes gradients using the chain rule in neural networks.",
                "text/plain",
            )
        },
    ).json()
    assert client.post(f"/api/documents/{doc['id']}/process", headers=headers).status_code == 200

    reply = client.post(
        "/api/chatbot/messages",
        headers=headers,
        json={"content": "Explain backpropagation gradients"},
    )
    assert reply.status_code == 200
    data = reply.json()
    assert "neural_nets.txt" in data["sources"]
    assert "Backpropagation" in data["assistant_message"]["content"]
