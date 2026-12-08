"""SQLAlchemy implementation of MessageRepositoryInterface."""

from typing import List, Optional

from sqlalchemy import desc
from sqlalchemy.orm import Session

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.message import Message
from repositories.base_repository import BaseRepository
from repositories.interfaces.message_repository_interface import (
    MessageRepositoryInterface,
)
from schemas.message import MessageCreate, MessageUpdate


class MessageRepository(BaseRepository[Message], MessageRepositoryInterface):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Message)

    def create_message(self, message: MessageCreate) -> Message:
        return self.add(Message(**message.model_dump()), commit=True)

    def list_by_thread(
        self,
        thread_id: str,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> List[Message]:
        return (
            self.db.query(Message)
            .filter(Message.threadId == thread_id)
            .order_by(desc(Message.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def list_messages(
        self, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT
    ) -> List[Message]:
        return (
            self.db.query(Message)
            .order_by(desc(Message.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def update_message(
        self, message_id: int, message_update: MessageUpdate
    ) -> Optional[Message]:
        db_message = self.get_by_id(message_id)
        if db_message is None:
            return None
        for field, value in message_update.model_dump(exclude_unset=True).items():
            setattr(db_message, field, value)
        self.db.commit()
        self.db.refresh(db_message)
        return db_message

    def delete_message(self, message_id: int) -> bool:
        db_message = self.get_by_id(message_id)
        if db_message is None:
            return False
        self.delete(db_message, commit=True)
        return True

    def count_by_thread(self, thread_id: str) -> int:
        return self.db.query(Message).filter(Message.threadId == thread_id).count()

    def search_by_content_and_dname(
        self, content: str, dName: str
    ) -> Optional[Message]:
        return (
            self.db.query(Message)
            .filter(Message.content == content, Message.dName == dName)
            .first()
        )

    def delete_by_thread(self, thread_id: str) -> int:
        deleted_count = (
            self.db.query(Message)
            .filter(Message.threadId == thread_id)
            .delete(synchronize_session=False)
        )
        self.db.commit()
        return int(deleted_count)
