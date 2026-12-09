"""Notification service contract."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.notification import (
    NotificationGeneralStatus,
    NotificationRespondStatus,
)
from schemas.notification import (
    NotificationCreate,
    NotificationListResponse,
    NotificationResponse,
    NotificationStatsResponse,
    NotificationUpdate,
)


class NotificationServiceInterface(ABC):
    @abstractmethod
    def create_notification(
        self,
        notification_data: NotificationCreate,
        *,
        target_user_id: Optional[int] = None,
    ) -> NotificationResponse:
        raise NotImplementedError

    @abstractmethod
    def list_user_notifications(
        self,
        user_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> NotificationListResponse:
        raise NotImplementedError

    @abstractmethod
    def get_user_notification(
        self, notification_id: int, user_id: int
    ) -> NotificationResponse:
        raise NotImplementedError

    @abstractmethod
    def update_user_notification(
        self,
        notification_id: int,
        notification_update: NotificationUpdate,
        user_id: int,
    ) -> NotificationResponse:
        raise NotImplementedError

    @abstractmethod
    def mark_all_read(self, user_id: int) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def delete_user_notification(
        self, notification_id: int, user_id: int
    ) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def update_respond_status_by_message(
        self,
        *,
        user_id: int,
        message: str,
        respond_status: NotificationRespondStatus,
    ) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def update_general_status_by_message(
        self,
        *,
        user_id: int,
        message: str,
        general_status: NotificationGeneralStatus,
    ) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def get_notification_stats(self, user_id: int) -> NotificationStatsResponse:
        raise NotImplementedError
