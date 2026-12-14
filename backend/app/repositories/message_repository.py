"""SQLAlchemy implementation of MessageRepositoryInterface with owner_id isolation."""

from typing import List, Optional

from sqlalchemy import desc
from sqlalchemy.orm import Session

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.message import Message
from repositories.base_repository import BaseRepository, clamp_pagination
from repositories.interfaces.message_repository_interface import (
    MessageRepositoryInterface,
)
from schemas.message import MessageCreate, MessageUpdate


class MessageRepository(BaseRepository[Message], MessageRepositoryInterface):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Message)

    def create_message(self, message: MessageCreate, owner_id: int) -> Message:
        return self.add(Message(**message.model_dump(), owner_id=owner_id), commit=True)

    def get_owned(self, message_id: int, owner_id: int) -> Optional[Message]:
        return (
            self.db.query(Message)
            .filter(Message.id == message_id, Message.owner_id == owner_id)
            .first()
        )

    def list_by_thread(
        self,
        thread_id: str,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> List[Message]:
        safe_skip, safe_limit = clamp_pagination(skip, limit)
        return (
            self.db.query(Message)
            .filter(Message.threadId == thread_id, Message.owner_id == owner_id)
            .order_by(desc(Message.created_at), desc(Message.id))
            .offset(safe_skip)
            .limit(safe_limit)
            .all()
        )

    def list_messages(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> List[Message]:
        safe_skip, safe_limit = clamp_pagination(skip, limit)
        return (
            self.db.query(Message)
            .filter(Message.owner_id == owner_id)
            .order_by(desc(Message.created_at), desc(Message.id))
            .offset(safe_skip)
            .limit(safe_limit)
            .all()
        )

    _UPDATABLE_FIELDS = frozenset({"threadId", "content", "dName"})

    def update_message(
        self, message_id: int, owner_id: int, message_update: MessageUpdate
    ) -> Optional[Message]:
        db_message = self.get_owned(message_id, owner_id)
        if db_message is None:
            return None
        for field, value in message_update.model_dump(exclude_unset=True).items():
            if field in self._UPDATABLE_FIELDS:
                setattr(db_message, field, value)
        self.db.commit()
        self.db.refresh(db_message)
        return db_message

    def delete_message(self, message_id: int, owner_id: int) -> bool:
        db_message = self.get_owned(message_id, owner_id)
        if db_message is None:
            return False
        self.delete(db_message, commit=True)
        return True

    def count_by_thread(self, thread_id: str, owner_id: int) -> int:
        return (
            self.db.query(Message)
            .filter(Message.threadId == thread_id, Message.owner_id == owner_id)
            .count()
        )

    def search_by_content_and_dname(
        self, owner_id: int, content: str, dName: str
    ) -> Optional[Message]:
        return (
            self.db.query(Message)
            .filter(
                Message.owner_id == owner_id,
                Message.content == content,
                Message.dName == dName,
            )
            .first()
        )

    def delete_by_thread(self, thread_id: str, owner_id: int) -> int:
        deleted_count = (
            self.db.query(Message)
            .filter(Message.threadId == thread_id, Message.owner_id == owner_id)
            .delete(synchronize_session=False)
        )
        self.db.commit()
        return int(deleted_count)
