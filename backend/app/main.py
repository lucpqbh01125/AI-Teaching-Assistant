"""FastAPI application entrypoint with centralized lifespan, CORS, and exception handling."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import models  # noqa: F401 - registers all SQLAlchemy models on Base.metadata
from core.config import settings
from core.exceptions import register_exception_handlers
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
    templates,
    trash,
    user,
)

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG_MODE else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize security validation and database tables on startup."""
    settings.validate_security()
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables verified/created successfully")
    except Exception:
        logger.exception("Error creating database tables during startup")
    yield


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

# Protected API routes (each route enforces Depends(get_current_user) cleanly — no double DB query)
app.include_router(user.router, prefix="/api/users", tags=["users"])
app.include_router(files.router, prefix="/api/files", tags=["files"])
app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
app.include_router(folders.router, prefix="/api/documents/folders", tags=["folders"])
app.include_router(folder_contents.router, prefix="/api/folders", tags=["folder-contents"])
app.include_router(trash.router, prefix="/api/trash", tags=["trash"])
app.include_router(calendar.router, prefix="/api/calendar", tags=["calendar"])
app.include_router(templates.router, prefix="/api/templates", tags=["templates"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["notifications"])
app.include_router(stats.router, prefix="/api/stats", tags=["stats"])
app.include_router(messages.router, prefix="/api/messages", tags=["messages"])
app.include_router(chatbot.router, prefix="/api/chatbot", tags=["chatbot"])


@app.get("/")
def read_root():
    return {"message": settings.APP_TITLE, "version": settings.APP_VERSION}
