"""Message management service with strict owner_id authorization."""

from typing import List, Optional

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from core.exceptions import NotFoundError
from repositories.interfaces.message_repository_interface import MessageRepositoryInterface
from schemas.message import MessageCreate, MessageRead, MessageUpdate
from services.interfaces.message_service_interface import MessageServiceInterface


class MessageService(MessageServiceInterface):
    def __init__(self, message_repo: MessageRepositoryInterface) -> None:
        self._message_repo = message_repo

    def create_new_message(
        self, message_data: MessageCreate, owner_id: int
    ) -> MessageRead:
        db_message = self._message_repo.create_message(message_data, owner_id=owner_id)
        return MessageRead.model_validate(db_message)

    def get_message_by_id(self, message_id: int, owner_id: int) -> MessageRead:
        db_message = self._message_repo.get_owned(message_id, owner_id)
        if db_message is None:
            raise NotFoundError("Message not found")
        return MessageRead.model_validate(db_message)

    def get_thread_messages(
        self,
        thread_id: str,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> List[MessageRead]:
        db_messages = self._message_repo.list_by_thread(
            thread_id, owner_id, skip=skip, limit=limit
        )
        return [MessageRead.model_validate(msg) for msg in db_messages]

    def get_all_messages(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> List[MessageRead]:
        db_messages = self._message_repo.list_messages(owner_id, skip=skip, limit=limit)
        return [MessageRead.model_validate(msg) for msg in db_messages]

    def update_message_by_id(
        self, message_id: int, owner_id: int, message_update: MessageUpdate
    ) -> MessageRead:
        db_message = self._message_repo.update_message(
            message_id, owner_id, message_update
        )
        if db_message is None:
            raise NotFoundError("Message not found")
        return MessageRead.model_validate(db_message)

    def delete_message_by_id(self, message_id: int, owner_id: int) -> bool:
        if not self._message_repo.delete_message(message_id, owner_id):
            raise NotFoundError("Message not found")
        return True

    def get_thread_message_count(self, thread_id: str, owner_id: int) -> int:
        return self._message_repo.count_by_thread(thread_id, owner_id)

    def search_message_by_content_and_dname(
        self, owner_id: int, content: str, dName: str
    ) -> Optional[MessageRead]:
        db_message = self._message_repo.search_by_content_and_dname(
            owner_id, content, dName
        )
        if db_message is None:
            return None
        return MessageRead.model_validate(db_message)
