"""SQLAlchemy implementation of FolderRepositoryInterface."""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Sequence

from sqlalchemy import and_, desc, func
from sqlalchemy.orm import Query, Session

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, DEFAULT_TRASH_RETENTION_DAYS
from models.document import Document
from models.folder import Folder
from repositories.base_repository import BaseRepository, clamp_pagination
from repositories.interfaces.folder_repository_interface import FolderRepositoryInterface
from schemas.folder import FolderCreate, FolderUpdate
from utils.datetime_utils import utc_now


class FolderRepository(BaseRepository[Folder], FolderRepositoryInterface):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Folder)

    def _build_owner_query(
        self,
        owner_id: int,
        *,
        include_deleted: bool = False,
        parent_id: Optional[int] = None,
    ) -> Query:
        query = self.db.query(Folder).filter(Folder.owner_id == owner_id)
        if not include_deleted:
            query = query.filter(Folder.is_deleted.is_(False))
        if parent_id is not None:
            query = query.filter(Folder.parent_id == parent_id)
        else:
            query = query.filter(Folder.parent_id.is_(None))
        return query

    def _build_trash_query(self, owner_id: int) -> Query:
        return self.db.query(Folder).filter(
            and_(Folder.owner_id == owner_id, Folder.is_deleted.is_(True))
        )

    def check_name_exists(
        self,
        name: str,
        owner_id: int,
        parent_id: Optional[int] = None,
        exclude_folder_id: Optional[int] = None,
    ) -> bool:
        query = self.db.query(Folder.id).filter(
            Folder.name == name,
            Folder.owner_id == owner_id,
            Folder.parent_id == parent_id,
            Folder.is_deleted.is_(False),
        )
        if exclude_folder_id is not None:
            query = query.filter(Folder.id != exclude_folder_id)
        return query.first() is not None

    def create_folder(self, folder_data: FolderCreate, owner_id: int) -> Folder:
        db_folder = Folder(
            name=folder_data.name,
            description=folder_data.description,
            parent_id=folder_data.parent_id,
            owner_id=owner_id,
        )
        return self.add(db_folder, commit=True)

    def get_active(self, folder_id: int) -> Optional[Folder]:
        return (
            self.db.query(Folder)
            .filter(and_(Folder.id == folder_id, Folder.is_deleted.is_(False)))
            .first()
        )

    def list_all_active_by_owner(
        self, owner_id: int, *, for_update: bool = False
    ) -> List[Folder]:
        query = (
            self.db.query(Folder)
            .filter(and_(Folder.owner_id == owner_id, Folder.is_deleted.is_(False)))
            .order_by(Folder.id)
        )
        if for_update:
            query = query.populate_existing().with_for_update()
        return query.all()

    def list_all_by_owner(self, owner_id: int) -> List[Folder]:
        return (
            self.db.query(Folder)
            .filter(Folder.owner_id == owner_id)
            .order_by(Folder.name, Folder.id)
            .all()
        )

    def list_by_owner(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        *,
        include_deleted: bool = False,
        parent_id: Optional[int] = None,
    ) -> List[Folder]:
        safe_skip, safe_limit = clamp_pagination(skip, limit)
        return (
            self._build_owner_query(
                owner_id, include_deleted=include_deleted, parent_id=parent_id
            )
            .order_by(Folder.name, Folder.id)
            .offset(safe_skip)
            .limit(safe_limit)
            .all()
        )

    def count_by_owner(
        self,
        owner_id: int,
        *,
        include_deleted: bool = False,
        parent_id: Optional[int] = None,
    ) -> int:
        return self._build_owner_query(
            owner_id, include_deleted=include_deleted, parent_id=parent_id
        ).count()

    _UPDATABLE_FIELDS = frozenset({"name", "description", "parent_id"})

    def update_folder(self, folder: Folder, folder_update: FolderUpdate) -> Folder:
        update_data = folder_update.model_dump(exclude_unset=True)
        if "parent_id" in update_data and update_data["parent_id"] == 0:
            update_data["parent_id"] = None
        for field, value in update_data.items():
            if field in self._UPDATABLE_FIELDS:
                setattr(folder, field, value)
        self.db.commit()
        self.db.refresh(folder)
        return folder

    def soft_delete(
        self,
        folder: Folder,
        *,
        commit: bool = True,
        deleted_at: Optional[datetime] = None,
    ) -> Folder:
        folder.is_deleted = True
        folder.deleted_at = deleted_at or utc_now()
        if commit:
            self.db.commit()
            self.db.refresh(folder)
        return folder

    def restore(
        self,
        folder: Folder,
        *,
        parent_id: Optional[int] = None,
        set_parent: bool = False,
        commit: bool = True,
    ) -> Folder:
        folder.is_deleted = False
        folder.deleted_at = None
        if set_parent:
            folder.parent_id = parent_id
        if commit:
            self.db.commit()
            self.db.refresh(folder)
        return folder

    def bulk_soft_delete_by_ids(
        self,
        folder_ids: Sequence[int],
        *,
        owner_id: int,
        deleted_at: Optional[datetime] = None,
        commit: bool = False,
    ) -> int:
        ids = list(set(folder_ids))
        if not ids:
            return 0
        ts = deleted_at or utc_now()
        updated = (
            self.db.query(Folder)
            .filter(
                Folder.id.in_(ids),
                Folder.owner_id == owner_id,
                Folder.is_deleted.is_(False),
            )
            .update(
                {Folder.is_deleted: True, Folder.deleted_at: ts},
                synchronize_session=False,
            )
        )
        if commit:
            self.db.commit()
        return int(updated)

    def bulk_restore_by_ids(
        self,
        folder_ids: Sequence[int],
        *,
        owner_id: int,
        commit: bool = False,
    ) -> int:
        ids = list(set(folder_ids))
        if not ids:
            return 0
        updated = (
            self.db.query(Folder)
            .filter(
                Folder.id.in_(ids),
                Folder.owner_id == owner_id,
                Folder.is_deleted.is_(True),
            )
            .update(
                {Folder.is_deleted: False, Folder.deleted_at: None},
                synchronize_session=False,
            )
        )
        if commit:
            self.db.commit()
        return int(updated)

    def bulk_hard_delete_by_ids(
        self,
        folder_ids: Sequence[int],
        *,
        owner_id: int,
        commit: bool = False,
    ) -> int:
        ids = list(set(folder_ids))
        if not ids:
            return 0
        # Break self-referential parent_id FKs (and any corrupted cycles) before bulk DELETE
        self.db.query(Folder).filter(
            Folder.id.in_(ids),
            Folder.owner_id == owner_id,
        ).update({Folder.parent_id: None}, synchronize_session=False)
        deleted = (
            self.db.query(Folder)
            .filter(
                Folder.id.in_(ids),
                Folder.owner_id == owner_id,
            )
            .delete(synchronize_session=False)
        )
        if commit:
            self.db.commit()
        return int(deleted)

    def get_document_counts_by_folder(
        self,
        owner_id: int,
        folder_ids: Optional[Sequence[int]] = None,
        *,
        is_deleted: Optional[bool] = False,
    ) -> Dict[int, int]:
        query = self.db.query(Document.folder_id, func.count(Document.id)).filter(
            Document.owner_id == owner_id,
            Document.folder_id.isnot(None),
        )
        if is_deleted is not None:
            query = query.filter(Document.is_deleted.is_(is_deleted))
        if folder_ids is not None:
            if not folder_ids:
                return {}
            query = query.filter(Document.folder_id.in_(list(folder_ids)))
        return dict(query.group_by(Document.folder_id).all())

    def get_document_sizes_by_folder(self, owner_id: int) -> Dict[int, int]:
        rows = (
            self.db.query(
                Document.folder_id, func.coalesce(func.sum(Document.file_size), 0)
            )
            .filter(
                Document.owner_id == owner_id,
                Document.is_deleted.is_(False),
                Document.folder_id.isnot(None),
            )
            .group_by(Document.folder_id)
            .all()
        )
        return {fid: int(total or 0) for fid, total in rows}

    def get_subfolder_counts_by_parent(
        self,
        owner_id: int,
        parent_ids: Optional[Sequence[int]] = None,
        *,
        is_deleted: Optional[bool] = False,
    ) -> Dict[int, int]:
        query = self.db.query(Folder.parent_id, func.count(Folder.id)).filter(
            Folder.owner_id == owner_id,
            Folder.parent_id.isnot(None),
        )
        if is_deleted is not None:
            query = query.filter(Folder.is_deleted.is_(is_deleted))
        if parent_ids is not None:
            if not parent_ids:
                return {}
            query = query.filter(Folder.parent_id.in_(list(parent_ids)))
        return dict(query.group_by(Folder.parent_id).all())

    def list_trash_by_owner(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> List[Folder]:
        return (
            self._build_trash_query(owner_id)
            .order_by(desc(Folder.deleted_at), desc(Folder.id))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count_trash_by_owner(self, owner_id: int) -> int:
        return self._build_trash_query(owner_id).count()

    def get_trash_by_ids(
        self, folder_ids: Sequence[int], owner_id: int
    ) -> Dict[int, Folder]:
        if not folder_ids:
            return {}
        rows = (
            self.db.query(Folder)
            .filter(
                and_(
                    Folder.id.in_(list(folder_ids)),
                    Folder.owner_id == owner_id,
                    Folder.is_deleted.is_(True),
                )
            )
            .all()
        )
        return {folder.id: folder for folder in rows}

    def list_expired(
        self,
        days: int = DEFAULT_TRASH_RETENTION_DAYS,
        *,
        owner_id: Optional[int] = None,
        limit: Optional[int] = None,
    ) -> List[Folder]:
        expiry_date = utc_now() - timedelta(days=days)
        query = self.db.query(Folder).filter(
            and_(Folder.is_deleted.is_(True), Folder.deleted_at <= expiry_date)
        )
        if owner_id is not None:
            query = query.filter(Folder.owner_id == owner_id)
        if limit is not None:
            query = query.limit(limit)
        return query.all()
