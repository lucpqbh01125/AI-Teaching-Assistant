"""Event reminder and notification delivery service contract."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List

from schemas.reminder import ReminderEventData, SendReminderItem


class ReminderServiceInterface(ABC):
    @abstractmethod
    def process_event_reminder(
        self, event_data: ReminderEventData
    ) -> List[Dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    async def send_reminders(
        self, items: List[SendReminderItem]
    ) -> List[Dict[str, Any]]:
        raise NotImplementedError
