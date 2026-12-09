"""FastAPI application entrypoint with lifespan, scheduler, real health check, and safe router order."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

import models  # noqa: F401 - registers all SQLAlchemy models on Base.metadata
from cache.redis_client import ping_redis
from core.config import settings
from core.exceptions import register_exception_handlers
from core.scheduler import start_scheduler, stop_scheduler
from database.session import Base, engine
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

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG_MODE else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Validate security, verify schema, and manage background scheduler + HTTPX lifecycle."""
    settings.validate_security()
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables verified/created successfully")
    except Exception:
        logger.exception("Error verifying database tables during startup")
        if settings.ENVIRONMENT == "production":
            raise

    start_scheduler()
    try:
        yield
    finally:
        stop_scheduler()
        await close_http_client()


app = FastAPI(
    title=settings.APP_TITLE,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    docs_url="/docs",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Public & internal service routes
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(info.router, prefix="/info", tags=["info"])
app.include_router(reminder.router, prefix="/reminder", tags=["reminder"])

# Protected API routes
# IMPORTANT: folders.router (/api/documents/folders) MUST be mounted BEFORE documents.router (/api/documents/{id})
app.include_router(user.router, prefix="/api/users", tags=["users"])
app.include_router(files.router, prefix="/api/files", tags=["files"])
app.include_router(folders.router, prefix="/api/documents/folders", tags=["folders"])
app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
app.include_router(folder_contents.router, prefix="/api/folders", tags=["folder-contents"])
app.include_router(trash.router, prefix="/api/trash", tags=["trash"])
app.include_router(calendar.router, prefix="/api/calendar", tags=["calendar"])
app.include_router(templates.router, prefix="/api/templates", tags=["templates"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["notifications"])
app.include_router(stats.router, prefix="/api/stats", tags=["stats"])
app.include_router(messages.router, prefix="/api/messages", tags=["messages"])
app.include_router(chatbot.router, prefix="/api/chatbot", tags=["chatbot"])
app.include_router(support.router, prefix="/api/support", tags=["support"])


@app.get("/")
def read_root():
    return {"message": settings.APP_TITLE, "version": settings.APP_VERSION}


@app.get("/health")
def health_check():
    """Verify real database and Redis connectivity."""
    db_ok = False
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_ok = True
    except Exception as exc:
        logger.warning("Healthcheck DB probe failed: %s", exc)

    redis_ok = ping_redis()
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
