"""Centralized application constants and domain enums."""

from enum import Enum


class SortBy(str, Enum):
    NAME_ASC = "name_asc"
    NAME_DESC = "name_desc"
    DATE_ASC = "date_asc"
    DATE_DESC = "date_desc"
    SIZE_ASC = "size_asc"
    SIZE_DESC = "size_desc"
    TYPE_ASC = "type_asc"
    TYPE_DESC = "type_desc"


class FilterBy(str, Enum):
    ALL = "all"
    FOLDER = "folder"
    FOLDERS = "folders"
    DOCUMENTS = "documents"
    PDF = "pdf"
    DOCX = "docx"
    PPTX = "pptx"
    XLSX = "xlsx"
    IMAGE = "image"


class TrashItemType(str, Enum):
    DOCUMENT = "document"
    FOLDER = "folder"


class TemplateCategory(str, Enum):
    GREETING = "greeting"
    DEADLINE = "deadline"
    HOMEWORK = "homework"
    ASSIGNMENT = "assignment"
    GENERAL = "general"
    REMINDER = "reminder"
    FEEDBACK = "feedback"


class StatsPeriod(str, Enum):
    WEEK = "week"
    MONTH = "month"


class ChartType(str, Enum):
    EVENTS = "events"
    DOCUMENTS = "documents"
    ACTIVITY = "activity"


# Pagination defaults
DEFAULT_SKIP = 0
DEFAULT_LIMIT = 100
MAX_LIMIT = 1000
MAX_BULK_TRASH_ITEMS = 100
MAX_REMINDER_BATCH_SIZE = 100
TRASH_EMPTY_BATCH_SIZE = 500

# Retention & reminder defaults
DEFAULT_TRASH_RETENTION_DAYS = 30
MAX_TRASH_RETENTION_DAYS = 365
DEFAULT_REMINDER_MINUTES = 15
MAX_REMINDER_MINUTES = 1440
REMINDER_LOOKAHEAD_HOURS = 24
DEFAULT_TIMEZONE_OFFSET_HOURS = 7

# Cache keys & TTLs (seconds)
CACHE_PREFIX_REVOKED_JTI = "revoked_jti:"
CACHE_PREFIX_RATE_LIMIT = "rate_limit:"
CACHE_KEY_CHATBOT_USER_PREFIX = "chatbot_user_"
SCHEDULER_LOCK_KEY = "scheduler:reminders_lock"
SCHEDULER_LOCK_TTL_SECONDS = 50
PROTECTED_CACHE_KEY_PREFIXES = (
    CACHE_PREFIX_REVOKED_JTI,
    CACHE_PREFIX_RATE_LIMIT,
    SCHEDULER_LOCK_KEY,
)
REDIS_RECONNECT_INTERVAL_SECONDS = 30.0
REDIS_FALLBACK_MAX_ENTRIES = 2048
REDIS_SECURITY_FALLBACK_MAX_ENTRIES = 16384
REDIS_SOCKET_TIMEOUT_SECONDS = 2

# File handling
DEFAULT_CONTENT_TYPE = "application/octet-stream"
FILE_UPLOAD_CHUNK_SIZE = 1024 * 1024  # 1MB
BYTES_PER_KB = 1024.0
FILE_SIZE_UNITS = ("B", "KB", "MB", "GB", "TB")
FILE_TYPE_MAPPING = {
    "pdf": "PDF",
    "docx": "DOCX",
    "doc": "DOC",
    "pptx": "PPTX",
    "ppt": "PPT",
    "xlsx": "XLSX",
    "xls": "XLS",
    "txt": "TXT",
    "jpg": "IMAGE",
    "jpeg": "IMAGE",
    "png": "IMAGE",
    "gif": "IMAGE",
    "webp": "IMAGE",
    "zip": "ARCHIVE",
    "rar": "ARCHIVE",
}
EXTENSION_MEDIA_TYPES = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".doc": "application/msword",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".ppt": "application/vnd.ms-powerpoint",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".xls": "application/vnd.ms-excel",
    ".txt": "text/plain; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}
FORBIDDEN_EXTENSIONS = frozenset(
    {
        ".php",
        ".phtml",
        ".html",
        ".htm",
        ".svg",
        ".js",
        ".mjs",
        ".exe",
        ".bat",
        ".cmd",
        ".sh",
        ".ps1",
        ".dll",
        ".com",
        ".jsp",
        ".asp",
        ".aspx",
    }
)
UNKNOWN_FILE_TYPE = "UNKNOWN"

# Stats / Charts
DEFAULT_EVENT_TYPE = "other"
DEFAULT_STATS_DAYS = 7
MAX_STATS_DAYS = 365
WEEKLY_STATS_PERIODS = 4
MONTHLY_STATS_PERIODS = 6
DAYS_PER_WEEK = 7
DAYS_PER_MONTH = 30
CHART_COLOR_PRIMARY_BG = "rgba(54, 162, 235, 0.2)"
CHART_COLOR_PRIMARY_BORDER = "rgba(54, 162, 235, 1)"
CHART_COLOR_SUCCESS_BG = "rgba(75, 192, 192, 0.2)"
CHART_COLOR_SUCCESS_BORDER = "rgba(75, 192, 192, 1)"

# Auth / Security
TOKEN_TYPE_BEARER = "bearer"
TOKEN_TYPE_ACCESS = "access"
TOKEN_TYPE_REFRESH = "refresh"
ALLOWED_JWT_ALGORITHMS = frozenset({"HS256", "HS384", "HS512"})
PASSWORD_HASH_SCHEME = "bcrypt"

# Chatbot / Support / User defaults
CHAT_ROLE_USER = "user"
CHAT_ROLE_AI = "ai"
CHAT_HISTORY_CONTEXT_LIMIT = 8
CHAT_RAG_DOC_LIMIT = 15
CHAT_RAG_UPCOMING_LIMIT = 5
LLM_CONNECT_TIMEOUT_SECONDS = 5.0
DEFAULT_UPCOMING_EVENTS_LIMIT = 10
MAX_UPCOMING_EVENTS_LIMIT = 100
SUPPORT_DEFAULT_CATEGORY = "general"
SUPPORT_DEFAULT_STATUS = "open"
DEFAULT_USER_ROLE = "lecturer"
FORBIDDEN_ROLE_TITLES = frozenset({"admin", "administrator", "superuser", "root", "system"})
DEFAULT_USER_PREFERENCES = {
    "desktopReminders": True,
    "soundAlerts": True,
    "weeklyDigest": False,
    "theme": "light",
    "language": "vi",
}

# Template variable pattern
TEMPLATE_VARIABLE_REGEX = r"\{\{([\w.]+)\}\}"

# Standard API error messages
ERR_NOT_AUTHENTICATED = "Could not validate credentials"
ERR_INVALID_CREDENTIALS = "Incorrect email or password"
ERR_INTERNAL_SERVER = "Internal server error"
ERR_FORBIDDEN = "You do not have permission to access this resource"
ERR_RATE_LIMIT = "Too many requests. Please try again shortly."
ERR_DOCUMENT_EXTRACTION_FAILED = "Unable to extract text from this document"
