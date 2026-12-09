"""Message service contract with strict owner_id isolation."""

from abc import ABC, abstractmethod
from typing import List, Optional

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from schemas.message import MessageCreate, MessageRead, MessageUpdate


class MessageServiceInterface(ABC):
    @abstractmethod
    def create_new_message(
        self, message_data: MessageCreate, owner_id: int
    ) -> MessageRead:
        raise NotImplementedError

    @abstractmethod
    def get_message_by_id(self, message_id: int, owner_id: int) -> MessageRead:
        raise NotImplementedError

    @abstractmethod
    def get_thread_messages(
        self,
        thread_id: str,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> List[MessageRead]:
        raise NotImplementedError

    @abstractmethod
    def get_all_messages(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> List[MessageRead]:
        raise NotImplementedError

    @abstractmethod
    def update_message_by_id(
        self, message_id: int, owner_id: int, message_update: MessageUpdate
    ) -> MessageRead:
        raise NotImplementedError

    @abstractmethod
    def delete_message_by_id(self, message_id: int, owner_id: int) -> bool:
        raise NotImplementedError

    @abstractmethod
    def get_thread_message_count(self, thread_id: str, owner_id: int) -> int:
        raise NotImplementedError

    @abstractmethod
    def search_message_by_content_and_dname(
        self, owner_id: int, content: str, dName: str
    ) -> Optional[MessageRead]:
        raise NotImplementedError
