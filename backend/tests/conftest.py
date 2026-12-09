"""Shared pytest fixtures for isolated SQLite in-memory API and security tests."""

import atexit
import os
import shutil
import tempfile
from pathlib import Path

# Configure test environment BEFORE importing app modules
_TEMP_UPLOAD_DIR = Path(tempfile.mkdtemp(prefix="ai_ta_test_uploads_"))
atexit.register(lambda: shutil.rmtree(_TEMP_UPLOAD_DIR, ignore_errors=True))
os.environ["ENVIRONMENT"] = "testing"
os.environ["SCHEDULER_ENABLED"] = "false"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["UPLOAD_DIR"] = str(_TEMP_UPLOAD_DIR)
os.environ["SECRET_KEY"] = "test-secret-key-at-least-32-characters-long"
os.environ["INTERNAL_API_KEY"] = "test-internal-api-key-secret"
os.environ["AI_PROVIDER"] = "fallback"

import pytest
from fastapi.testclient import TestClient

from cache.redis_client import reset_fallback_caches
from database.session import Base, engine
from main import app


@pytest.fixture(autouse=True)
def reset_database():
    """Recreate a clean schema and reset in-memory caches for every test."""
    reset_fallback_caches()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    reset_fallback_caches()


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


def register_and_login(
    client: TestClient,
    *,
    email: str = "lecturer@example.com",
    name: str = "Dr. Nguyen",
    password: str = "SecurePass123!",
):
    reg_res = client.post(
        "/auth/create",
        json={"name": name, "email": email, "password": password},
    )
    assert reg_res.status_code == 201, reg_res.text
    user = reg_res.json()

    login_res = client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )
    assert login_res.status_code == 200, login_res.text
    tokens = login_res.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    return user, tokens, headers
