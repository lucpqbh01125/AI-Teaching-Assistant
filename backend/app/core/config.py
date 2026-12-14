"""Centralized application configuration loaded from environment variables and optional .env file."""

import logging
import os
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from sqlalchemy.engine import URL

from core.constants import ALLOWED_JWT_ALGORITHMS, FORBIDDEN_EXTENSIONS

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env", override=False)

_INSECURE_SECRET_DEFAULTS = {
    "",
    "your_secret_key",
    "change-me-to-a-strong-random-secret-key-min-32-chars",
    "dev-only-secret-key-do-not-use-in-production-32chars",
}
_INSECURE_INTERNAL_KEYS = {
    "",
    "change-me-to-a-strong-internal-api-key",
    "dev-only-internal-key-change-in-production",
}
_INSECURE_DB_PASSWORDS = {
    "",
    "dev_local_password",
    "change_me_db_password",
    "password",
    "root",
}


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_csv(value: str) -> List[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def _parse_allowed_extensions(raw: str) -> List[str]:
    extensions: List[str] = []
    for item in _parse_csv(raw):
        cleaned = item.lstrip(".").lower()
        if not cleaned:
            continue
        normalized = f".{cleaned}"
        if normalized not in FORBIDDEN_EXTENSIONS:
            extensions.append(normalized)
    return extensions


def _resolve_environment() -> str:
    raw = os.getenv("ENVIRONMENT") or os.getenv("ENV") or "development"
    normalized = raw.strip().lower()
    if normalized in {"prod", "production"}:
        return "production"
    if normalized in {"stage", "staging"}:
        return "staging"
    if normalized in {"test", "testing"}:
        return "testing"
    return "development"


class Settings:
    # Application settings
    APP_TITLE: str = os.getenv("APP_TITLE", "AI Teaching Assistant API")
    APP_DESCRIPTION: str = os.getenv(
        "APP_DESCRIPTION",
        "Backend API for AI Teaching Assistant with FastAPI, MySQL, Redis, Document RAG, and Scheduler",
    )
    APP_VERSION: str = os.getenv("APP_VERSION", "2.0.0")
    ENVIRONMENT: str = _resolve_environment()
    DEBUG_MODE: bool = _parse_bool(os.getenv("DEBUG_MODE"), default=False)
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").strip().upper()

    # Database settings
    DATABASE_URL_OVERRIDE: str = os.getenv("DATABASE_URL", "").strip()
    DB_HOST: str = os.getenv("DB_HOST", "db")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_USER: str = os.getenv("DB_USER", "ai_ta_user")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "dev_local_password")
    DB_NAME: str = os.getenv("DB_NAME", "ai_teaching_assistant")
    DB_POOL_SIZE: int = int(os.getenv("DB_POOL_SIZE", "10"))
    DB_MAX_OVERFLOW: int = int(os.getenv("DB_MAX_OVERFLOW", "20"))
    DB_POOL_RECYCLE: int = int(os.getenv("DB_POOL_RECYCLE", "3600"))

    # JWT & Security settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-only-secret-key-do-not-use-in-production-32chars")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    INTERNAL_API_KEY: str = os.getenv("INTERNAL_API_KEY", "")

    # Auth rate limits
    AUTH_RATE_LIMIT_MAX: int = int(os.getenv("AUTH_RATE_LIMIT_MAX", "20"))
    AUTH_RATE_LIMIT_WINDOW_SECONDS: int = int(os.getenv("AUTH_RATE_LIMIT_WINDOW_SECONDS", "60"))
    TRUSTED_PROXIES: List[str] = _parse_csv(os.getenv("TRUSTED_PROXIES", ""))

    # CORS settings
    CORS_ORIGINS: List[str] = _parse_csv(
        os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
        )
    )

    # Redis settings
    REDIS_URL: str = os.getenv("REDIS_URL", "").strip()
    REDIS_HOST: str = os.getenv("REDIS_HOST", "redis")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB: int = int(os.getenv("REDIS_DB", "0"))
    REDIS_PASSWORD: str = os.getenv("REDIS_PASSWORD", "")
    REDIS_DEFAULT_TTL: int = int(os.getenv("REDIS_DEFAULT_TTL", "3600"))

    # File storage settings
    UPLOAD_DIR: Path = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads"))).resolve()
    MAX_UPLOAD_SIZE_MB: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "20"))
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", str(MAX_UPLOAD_SIZE_MB * 1024 * 1024)))
    ALLOWED_EXTENSIONS: List[str] = _parse_allowed_extensions(
        os.getenv(
            "ALLOWED_EXTENSIONS",
            ".pdf,.docx,.pptx,.xlsx,.txt,.png,.jpg,.jpeg,.webp",
        )
    )

    # Background scheduler
    SCHEDULER_ENABLED: bool = _parse_bool(
        os.getenv("SCHEDULER_ENABLED"),
        default=(_resolve_environment() != "testing"),
    )
    REMINDER_POLL_INTERVAL_SECONDS: int = int(
        os.getenv("REMINDER_POLL_INTERVAL_SECONDS", "60")
    )

    # AI Chatbot / LLM Provider settings
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "auto").strip().lower()
    AI_MODEL: str = os.getenv("AI_MODEL", "gemini-2.0-flash").strip()
    AI_TIMEOUT_SECONDS: int = int(os.getenv("AI_TIMEOUT_SECONDS", "30"))
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "").strip()
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
    AI_SERVICE_URL: str = os.getenv("AI_SERVICE_URL", "").strip()

    def validate_security(self) -> None:
        is_deployed = self.ENVIRONMENT in {"production", "staging"}

        if self.ALGORITHM not in ALLOWED_JWT_ALGORITHMS:
            raise RuntimeError(
                f"Unsupported JWT ALGORITHM '{self.ALGORITHM}'. "
                f"Allowed: {sorted(ALLOWED_JWT_ALGORITHMS)}"
            )

        if self.SECRET_KEY in _INSECURE_SECRET_DEFAULTS or len(self.SECRET_KEY) < 32:
            message = (
                "SECRET_KEY is weak or using an insecure default value; "
                "set a strong >=32-char SECRET_KEY in environment."
            )
            if is_deployed:
                raise RuntimeError(message)
            logger.warning(message)

        if is_deployed and self.INTERNAL_API_KEY in _INSECURE_INTERNAL_KEYS:
            raise RuntimeError(
                "INTERNAL_API_KEY must be explicitly configured with a strong secret in staging/production."
            )

        if (
            is_deployed
            and not self.DATABASE_URL_OVERRIDE
            and self.DB_PASSWORD in _INSECURE_DB_PASSWORDS
        ):
            raise RuntimeError(
                "DB_PASSWORD must not use an insecure default value in staging/production."
            )

        if "*" in self.CORS_ORIGINS:
            message = "CORS_ORIGINS must not contain wildcard '*' when allow_credentials=True."
            if is_deployed:
                raise RuntimeError(message)
            logger.warning("%s Stripping '*' from CORS_ORIGINS.", message)
            self.CORS_ORIGINS[:] = [origin for origin in self.CORS_ORIGINS if origin != "*"]

    @property
    def database_url(self) -> str:
        if self.DATABASE_URL_OVERRIDE:
            return self.DATABASE_URL_OVERRIDE
        return URL.create(
            drivername="mysql+pymysql",
            username=self.DB_USER,
            password=self.DB_PASSWORD,
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME,
        ).render_as_string(hide_password=False)


settings = Settings()
