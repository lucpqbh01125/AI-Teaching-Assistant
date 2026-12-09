"""SQLAlchemy implementation of DocumentRepositoryInterface."""

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Sequence, Union

from sqlalchemy import and_, desc
from sqlalchemy.orm import Query, Session, joinedload

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, DEFAULT_TRASH_RETENTION_DAYS
from models.document import Document, DocumentStatus
from repositories.base_repository import BaseRepository
from repositories.interfaces.document_repository_interface import (
    DocumentRepositoryInterface,
)
from schemas.document import DocumentUpdate
from utils.datetime_utils import utc_now


class DocumentRepository(BaseRepository[Document], DocumentRepositoryInterface):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Document)

    def _build_owner_query(
        self,
        owner_id: int,
        *,
        include_deleted: bool = False,
        folder_id: Optional[Union[int, str]] = None,
    ) -> Query:
        query = self.db.query(Document).filter(Document.owner_id == owner_id)
        if not include_deleted:
            query = query.filter(Document.is_deleted.is_(False))
        if folder_id == "all":
            pass
        elif folder_id is not None:
            query = query.filter(Document.folder_id == folder_id)
        else:
            query = query.filter(Document.folder_id.is_(None))
        return query

    def _build_trash_query(self, owner_id: int) -> Query:
        return self.db.query(Document).filter(
            and_(Document.owner_id == owner_id, Document.is_deleted.is_(True))
        )

    def get_by_id(self, entity_id: int) -> Optional[Document]:
        return (
            self.db.query(Document)
            .options(joinedload(Document.folder))
            .filter(Document.id == entity_id)
            .first()
        )

    def check_name_exists(
        self,
        original_name: str,
        owner_id: int,
        folder_id: Optional[int] = None,
        exclude_document_id: Optional[int] = None,
    ) -> bool:
        query = self.db.query(Document.id).filter(
            Document.original_name == original_name,
            Document.owner_id == owner_id,
            Document.folder_id == folder_id,
            Document.is_deleted.is_(False),
        )
        if exclude_document_id is not None:
            query = query.filter(Document.id != exclude_document_id)
        return query.first() is not None

    def create_document(self, document_data: Dict[str, Any], owner_id: int) -> Document:
        db_document = Document(**document_data, owner_id=owner_id)
        return self.add(db_document, commit=True)

    def get_active(self, document_id: int) -> Optional[Document]:
        return (
            self.db.query(Document)
            .options(joinedload(Document.folder))
            .filter(and_(Document.id == document_id, Document.is_deleted.is_(False)))
            .first()
        )

    def list_by_owner(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        *,
        include_deleted: bool = False,
        folder_id: Optional[Union[int, str]] = None,
    ) -> List[Document]:
        return (
            self._build_owner_query(
                owner_id, include_deleted=include_deleted, folder_id=folder_id
            )
            .options(joinedload(Document.folder))
            .order_by(desc(Document.created_at), desc(Document.id))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count_by_owner(
        self,
        owner_id: int,
        *,
        include_deleted: bool = False,
        folder_id: Optional[Union[int, str]] = None,
    ) -> int:
        return self._build_owner_query(
            owner_id, include_deleted=include_deleted, folder_id=folder_id
        ).count()

    def update_document(
        self, document: Document, document_update: DocumentUpdate
    ) -> Document:
        update_data = document_update.model_dump(exclude_unset=True)
        if "status" in update_data and isinstance(update_data["status"], DocumentStatus):
            update_data["status"] = update_data["status"].value
        for key, value in update_data.items():
            setattr(document, key, value)
        self.db.commit()
        self.db.refresh(document)
        return document

    def update_processing_result(
        self,
        document: Document,
        *,
        status: str,
        extracted_text: Optional[str] = None,
        processing_error: Optional[str] = None,
    ) -> Document:
        document.status = status
        if extracted_text is not None:
            document.extracted_text = extracted_text
        document.processing_error = processing_error
        self.db.commit()
        self.db.refresh(document)
        return document

    def list_ready_with_text(self, owner_id: int, limit: int = 8) -> List[Document]:
        return (
            self.db.query(Document)
            .filter(
                Document.owner_id == owner_id,
                Document.is_deleted.is_(False),
                Document.extracted_text.isnot(None),
                Document.extracted_text != "",
            )
            .order_by(desc(Document.updated_at), desc(Document.id))
            .limit(limit)
            .all()
        )

    def soft_delete(
        self,
        document: Document,
        *,
        commit: bool = True,
        deleted_at: Optional[datetime] = None,
    ) -> Document:
        document.status = DocumentStatus.DELETED.value
        document.is_deleted = True
        document.deleted_at = deleted_at or utc_now()
        if commit:
            self.db.commit()
            self.db.refresh(document)
        return document

    def restore(
        self,
        document: Document,
        folder_id: Optional[int] = None,
        *,
        set_folder: bool = False,
        commit: bool = True,
    ) -> Document:
        document.status = (
            DocumentStatus.READY.value
            if document.extracted_text
            else DocumentStatus.UPLOADED.value
        )
        document.is_deleted = False
        document.deleted_at = None
        if set_folder or folder_id is not None:
            document.folder_id = folder_id
        if commit:
            self.db.commit()
            self.db.refresh(document)
        return document

    def list_trash_by_owner(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> List[Document]:
        return (
            self._build_trash_query(owner_id)
            .options(joinedload(Document.folder))
            .order_by(desc(Document.deleted_at), desc(Document.id))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count_trash_by_owner(self, owner_id: int) -> int:
        return self._build_trash_query(owner_id).count()

    def get_trash_by_ids(
        self, document_ids: Sequence[int], owner_id: int
    ) -> Dict[int, Document]:
        if not document_ids:
            return {}
        rows = (
            self.db.query(Document)
            .filter(
                and_(
                    Document.id.in_(list(document_ids)),
                    Document.owner_id == owner_id,
                    Document.is_deleted.is_(True),
                )
            )
            .all()
        )
        return {doc.id: doc for doc in rows}

    def list_in_folders(
        self,
        folder_ids: Sequence[int],
        owner_id: Optional[int] = None,
        *,
        is_deleted: Optional[bool] = None,
    ) -> List[Document]:
        if not folder_ids:
            return []
        query = self.db.query(Document).filter(Document.folder_id.in_(list(folder_ids)))
        if owner_id is not None:
            query = query.filter(Document.owner_id == owner_id)
        if is_deleted is not None:
            query = query.filter(Document.is_deleted.is_(is_deleted))
        return query.all()

    def list_expired(
        self,
        days: int = DEFAULT_TRASH_RETENTION_DAYS,
        *,
        owner_id: Optional[int] = None,
        limit: Optional[int] = None,
    ) -> List[Document]:
        expiry_date = utc_now() - timedelta(days=days)
        query = self.db.query(Document).filter(
            and_(Document.is_deleted.is_(True), Document.deleted_at <= expiry_date)
        )
        if owner_id is not None:
            query = query.filter(Document.owner_id == owner_id)
        if limit is not None:
            query = query.limit(limit)
        return query.all()

    def move_to_folder(
        self, document: Document, folder_id: Optional[int]
    ) -> Document:
        document.folder_id = folder_id
        self.db.commit()
        self.db.refresh(document)
        return document

    def get_latest_by_owner(self, owner_id: int) -> Optional[Document]:
        return (
            self.db.query(Document)
            .filter(and_(Document.owner_id == owner_id, Document.is_deleted.is_(False)))
            .order_by(desc(Document.created_at), desc(Document.id))
            .first()
        )
