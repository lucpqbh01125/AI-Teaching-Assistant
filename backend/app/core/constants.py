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

# Retention & reminder defaults
DEFAULT_TRASH_RETENTION_DAYS = 30
MAX_TRASH_RETENTION_DAYS = 365
DEFAULT_REMINDER_MINUTES = 15
MAX_REMINDER_MINUTES = 1440
REMINDER_TOLERANCE_MINUTES = 5
REMINDER_LOOKAHEAD_HOURS = 24
DEFAULT_TIMEZONE_OFFSET_HOURS = 7
REMINDER_POLL_INTERVAL_SECONDS = 60

# Cache keys & TTLs (seconds)
CACHE_KEY_SERVER_TIME = "server_time_info"
CACHE_TTL_SERVER_TIME = 30
CACHE_KEY_LAST_DOWNLOAD_PREFIX = "last_downloaded_file:user_"
CACHE_TTL_LAST_DOWNLOAD = 5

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
    "zip": "ARCHIVE",
    "rar": "ARCHIVE",
}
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
PASSWORD_HASH_SCHEME = "bcrypt"
HTTP_CLIENT_TIMEOUT_SECONDS = 15

# Template variable pattern
TEMPLATE_VARIABLE_REGEX = r"\{\{([\w.]+)\}\}"

# Standard API error messages
ERR_NOT_AUTHENTICATED = "Could not validate credentials"
ERR_INVALID_CREDENTIALS = "Incorrect email or password"
ERR_INTERNAL_SERVER = "Internal server error"
ERR_FORBIDDEN = "You do not have permission to access this resource"
