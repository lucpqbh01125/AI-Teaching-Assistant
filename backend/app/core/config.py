"""Centralized application configuration loaded from environment variables."""

import logging
import os
from pathlib import Path
from typing import List

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent.parent

_DEFAULT_INSECURE_SECRET = "your_secret_key"


def _parse_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_csv(value: str) -> List[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


class Settings:
    # Application settings
    APP_TITLE: str = os.getenv("APP_TITLE", "AI Teaching Assistant API")
    APP_DESCRIPTION: str = os.getenv(
        "APP_DESCRIPTION",
        "Backend API for AI Teaching Assistant with FastAPI, MySQL, and Redis",
    )
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development").lower()
    DEBUG_MODE: bool = _parse_bool(os.getenv("DEBUG_MODE"), default=False)

    # Database settings
    DB_HOST: str = os.getenv("DB_HOST", "db")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_USER: str = os.getenv("DB_USER", "testuser")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "testpass")
    DB_NAME: str = os.getenv("DB_NAME", "testdb")
    DB_POOL_SIZE: int = int(os.getenv("DB_POOL_SIZE", "10"))
    DB_MAX_OVERFLOW: int = int(os.getenv("DB_MAX_OVERFLOW", "20"))
    DB_POOL_RECYCLE: int = int(os.getenv("DB_POOL_RECYCLE", "3600"))

    # JWT settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", _DEFAULT_INSECURE_SECRET)
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

    # Optional internal service API key (for bot/cron endpoints such as /reminder and /notifications/external)
    INTERNAL_API_KEY: str = os.getenv("INTERNAL_API_KEY", "")

    # CORS settings
    CORS_ORIGINS: List[str] = _parse_csv(
        os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
        )
    )

    # Redis settings
    REDIS_HOST: str = os.getenv("REDIS_HOST", "redis")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB: int = int(os.getenv("REDIS_DB", "0"))
    REDIS_PASSWORD: str = os.getenv("REDIS_PASSWORD", "")
    REDIS_DEFAULT_TTL: int = int(os.getenv("REDIS_DEFAULT_TTL", "3600"))

    # File storage settings
    UPLOAD_DIR: Path = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads"))).resolve()
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", str(10 * 1024 * 1024)))
    ALLOWED_EXTENSIONS: List[str] = [
        ext.lower() for ext in _parse_csv(os.getenv("ALLOWED_EXTENSIONS", ".pdf,.docx,.pptx"))
    ]

    # External service settings
    AI_SERVICE_URL: str = os.getenv("AI_SERVICE_URL", "http://localhost:5000/api")
    BACKEND_URL: str = os.getenv("BACKEND_URL", "http://localhost:8000")

    def validate_security(self) -> None:
        if self.SECRET_KEY == _DEFAULT_INSECURE_SECRET:
            message = "SECRET_KEY is using the insecure default value; set SECRET_KEY in environment."
            if self.ENVIRONMENT == "production":
                raise RuntimeError(message)
            logger.warning(message)

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )


settings = Settings()
