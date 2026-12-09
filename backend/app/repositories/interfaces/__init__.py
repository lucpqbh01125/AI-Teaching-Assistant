"""Repository interface exports."""

from .base_repository_interface import BaseRepositoryInterface
from .document_repository_interface import DocumentRepositoryInterface
from .event_repository_interface import EventRepositoryInterface
from .folder_repository_interface import FolderRepositoryInterface
from .message_repository_interface import MessageRepositoryInterface
from .notification_repository_interface import NotificationRepositoryInterface
from .stats_repository_interface import StatsRepositoryInterface
from .support_ticket_repository_interface import SupportTicketRepositoryInterface
from .template_repository_interface import TemplateRepositoryInterface
from .user_repository_interface import UserRepositoryInterface

__all__ = [
    "BaseRepositoryInterface",
    "UserRepositoryInterface",
    "DocumentRepositoryInterface",
    "FolderRepositoryInterface",
    "EventRepositoryInterface",
    "NotificationRepositoryInterface",
    "TemplateRepositoryInterface",
    "MessageRepositoryInterface",
    "StatsRepositoryInterface",
    "SupportTicketRepositoryInterface",
]
