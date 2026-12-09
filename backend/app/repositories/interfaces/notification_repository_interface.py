"""Notification repository contract."""

from abc import abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.notification import (
    Notification,
    NotificationEventStatus,
    NotificationGeneralStatus,
    NotificationRespondStatus,
    NotificationType,
)
from repositories.interfaces.base_repository_interface import BaseRepositoryInterface
from schemas.notification import NotificationCreate, NotificationUpdate


class NotificationRepositoryInterface(BaseRepositoryInterface[Notification]):
    @abstractmethod
    def create_notification(
        self,
        notification: NotificationCreate,
        *,
        user_id: int,
        event_status: Optional[NotificationEventStatus],
        respond_status: Optional[NotificationRespondStatus],
        general_status: Optional[NotificationGeneralStatus],
        commit: bool = True,
    ) -> Notification:
        raise NotImplementedError

    @abstractmethod
    def get_existing_event_notification_pairs(
        self, event_ids: Sequence[int]
    ) -> Set[Tuple[int, int]]:
        raise NotImplementedError

    @abstractmethod
    def mark_due_scheduled_general_sent(
        self, now: datetime, *, commit: bool = False
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    def list_by_user(
        self,
        user_id: int,
        *,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> List[Notification]:
        raise NotImplementedError

    @abstractmethod
    def count_by_user(self, user_id: int) -> int:
        raise NotImplementedError

    @abstractmethod
    def update_notification(
        self, notification: Notification, notification_update: NotificationUpdate
    ) -> Notification:
        raise NotImplementedError

    @abstractmethod
    def mark_all_read(self, user_id: int) -> int:
        raise NotImplementedError

    @abstractmethod
    def update_status_by_message(
        self,
        *,
        user_id: int,
        message: str,
        notification_type: NotificationType,
        status_field: str,
        status_value: Any,
    ) -> List[Notification]:
        raise NotImplementedError

    @abstractmethod
    def get_stats(self, user_id: int) -> Dict[str, Any]:
        raise NotImplementedError
