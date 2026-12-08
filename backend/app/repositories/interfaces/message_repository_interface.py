"""Message repository contract."""

from abc import abstractmethod
from typing import List, Optional

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.message import Message
from repositories.interfaces.base_repository_interface import BaseRepositoryInterface
from schemas.message import MessageCreate, MessageUpdate


class MessageRepositoryInterface(BaseRepositoryInterface[Message]):
    @abstractmethod
    def create_message(self, message: MessageCreate) -> Message:
        raise NotImplementedError

    @abstractmethod
    def list_by_thread(
        self, thread_id: str, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT
    ) -> List[Message]:
        raise NotImplementedError

    @abstractmethod
    def list_messages(
        self, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT
    ) -> List[Message]:
        raise NotImplementedError

    @abstractmethod
    def update_message(
        self, message_id: int, message_update: MessageUpdate
    ) -> Optional[Message]:
        raise NotImplementedError

    @abstractmethod
    def delete_message(self, message_id: int) -> bool:
        raise NotImplementedError

    @abstractmethod
    def count_by_thread(self, thread_id: str) -> int:
        raise NotImplementedError

    @abstractmethod
    def search_by_content_and_dname(self, content: str, dName: str) -> Optional[Message]:
        raise NotImplementedError

    @abstractmethod
    def delete_by_thread(self, thread_id: str) -> int:
        raise NotImplementedError
