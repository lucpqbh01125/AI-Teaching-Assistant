"""FastAPI application entrypoint with lifespan, scheduler, real health check, and safe router order."""

import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

import models  # noqa: F401 - registers all SQLAlchemy models on Base.metadata
from cache.redis_client import close_redis, ping_redis
from core.config import settings
from core.exceptions import register_exception_handlers
from core.middleware import RequestContextMiddleware
from core.scheduler import start_scheduler, stop_scheduler
from database.session import Base, engine
from dependencies.deps import get_current_user
from routes import auth, info, reminder
from routes.api import (
    calendar,
    chatbot,
    documents,
    files,
    folder_contents,
    folders,
    messages,
    notifications,
    stats,
    support,
    templates,
    trash,
    user,
)
from services.llm_provider import close_http_client

_log_level = (
    logging.DEBUG
    if settings.DEBUG_MODE
    else getattr(logging, settings.LOG_LEVEL, logging.INFO)
)
logging.basicConfig(
    level=_log_level,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Validate security, verify schema (dev/test only), and manage scheduler + HTTPX lifecycle."""
    settings.validate_security()
    if settings.ENVIRONMENT in {"development", "testing"}:
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("Database tables verified/created successfully")
        except Exception:
            logger.exception("Error verifying database tables during startup")

    start_scheduler()
    try:
        yield
    finally:
        stop_scheduler(wait=True)
        await close_http_client()
        close_redis()
        if settings.ENVIRONMENT != "testing":
            engine.dispose()


_hide_docs = settings.ENVIRONMENT in {"production", "staging"}
app = FastAPI(
    title=settings.APP_TITLE,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    docs_url=None if _hide_docs else "/docs",
    redoc_url=None if _hide_docs else "/redoc",
    openapi_url=None if _hide_docs else "/openapi.json",
    lifespan=lifespan,
)

register_exception_handlers(app)

_safe_cors_origins = [origin for origin in settings.CORS_ORIGINS if origin != "*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_safe_cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "X-Internal-API-Key",
        "X-Request-ID",
        "Accept",
        "Origin",
    ],
    expose_headers=["X-Request-ID", "Content-Disposition", "Date"],
)
app.add_middleware(RequestContextMiddleware)

# Public & internal service routes
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(info.router, prefix="/info", tags=["info"])
app.include_router(reminder.router, prefix="/reminder", tags=["reminder"])

# Protected API routes (secure by default via router-level auth guard)
# IMPORTANT: folders.router (/api/documents/folders) MUST be mounted BEFORE documents.router (/api/documents/{id})
_auth_deps = [Depends(get_current_user)]
app.include_router(user.router, prefix="/api/users", tags=["users"], dependencies=_auth_deps)
app.include_router(files.router, prefix="/api/files", tags=["files"], dependencies=_auth_deps)
app.include_router(
    folders.router, prefix="/api/documents/folders", tags=["folders"], dependencies=_auth_deps
)
app.include_router(
    documents.router, prefix="/api/documents", tags=["documents"], dependencies=_auth_deps
)
app.include_router(
    folder_contents.router,
    prefix="/api/folders",
    tags=["folder-contents"],
    dependencies=_auth_deps,
)
app.include_router(trash.router, prefix="/api/trash", tags=["trash"], dependencies=_auth_deps)
app.include_router(
    calendar.router, prefix="/api/calendar", tags=["calendar"], dependencies=_auth_deps
)
app.include_router(
    templates.router, prefix="/api/templates", tags=["templates"], dependencies=_auth_deps
)
# notifications.router enforces auth per-endpoint because /external also accepts X-Internal-API-Key
app.include_router(notifications.router, prefix="/api/notifications", tags=["notifications"])
app.include_router(stats.router, prefix="/api/stats", tags=["stats"], dependencies=_auth_deps)
app.include_router(
    messages.router, prefix="/api/messages", tags=["messages"], dependencies=_auth_deps
)
# chatbot.router enforces auth per-endpoint so async POST /messages uses detached auth without holding a DB pool connection
app.include_router(chatbot.router, prefix="/api/chatbot", tags=["chatbot"])
app.include_router(
    support.router, prefix="/api/support", tags=["support"], dependencies=_auth_deps
)


@app.get("/")
def read_root():
    return {"message": settings.APP_TITLE, "version": settings.APP_VERSION}


def _probe_readiness() -> tuple[bool, bool]:
    db_ok = False
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_ok = True
    except Exception as exc:
        logger.warning("Readiness DB probe failed: %s", type(exc).__name__)
    return db_ok, ping_redis()


@app.get("/health/live")
def liveness_check():
    """Zero-I/O process liveness probe for container orchestrators."""
    return {"status": "alive", "version": settings.APP_VERSION}


@app.get("/health/ready")
def readiness_check():
    """Verify DB and Redis readiness; fail readiness in production/staging if Redis is unavailable."""
    db_ok, redis_ok = _probe_readiness()
    require_redis = settings.ENVIRONMENT in {"production", "staging"}
    ready = db_ok and (redis_ok or not require_redis)
    payload = {
        "status": "ready" if ready else "not_ready",
        "database": "connected" if db_ok else "disconnected",
        "redis": "connected" if redis_ok else "fallback_memory",
        "version": settings.APP_VERSION,
    }
    return JSONResponse(
        content=payload,
        status_code=status.HTTP_200_OK if ready else status.HTTP_503_SERVICE_UNAVAILABLE,
    )


@app.get("/health")
def health_check():
    """Verify real database and Redis connectivity (backward-compatible aggregate health endpoint)."""
    db_ok, redis_ok = _probe_readiness()
    payload = {
        "status": "healthy" if db_ok else "unhealthy",
        "database": "connected" if db_ok else "disconnected",
        "redis": "connected" if redis_ok else "fallback_memory",
        "version": settings.APP_VERSION,
    }
    return JSONResponse(
        content=payload,
        status_code=status.HTTP_200_OK if db_ok else status.HTTP_503_SERVICE_UNAVAILABLE,
    )
