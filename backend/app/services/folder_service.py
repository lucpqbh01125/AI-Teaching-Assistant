"""Folder management business logic with cycle detection and O(N) tree/count queries."""

from collections import defaultdict
from typing import Any, Dict, List, Optional

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, DEFAULT_TRASH_RETENTION_DAYS
from core.exceptions import (
    BadRequestError,
    ConflictError,
    NotFoundError,
    ensure_owned_resource,
)
from models.folder import Folder
from repositories.interfaces.document_repository_interface import DocumentRepositoryInterface
from repositories.interfaces.folder_repository_interface import FolderRepositoryInterface
from schemas.folder import (
    FolderCreate,
    FolderListResponse,
    FolderMove,
    FolderResponse,
    FolderTrashResponse,
    FolderTreeNode,
    FolderTreeResponse,
    FolderUpdate,
)
from services.interfaces.folder_service_interface import FolderServiceInterface
from utils.datetime_utils import utc_now
from utils.file_handler import delete_file


def _to_folder_response(
    folder: Folder, *, document_count: int = 0, subfolder_count: int = 0
) -> FolderResponse:
    base = FolderResponse.model_validate(folder)
    return base.model_copy(
        update={
            "document_count": document_count,
            "subfolder_count": subfolder_count,
        }
    )


class FolderService(FolderServiceInterface):
    def __init__(
        self,
        folder_repo: FolderRepositoryInterface,
        document_repo: DocumentRepositoryInterface,
    ) -> None:
        self._folder_repo = folder_repo
        self._document_repo = document_repo

    def _get_owned_active_folder(self, folder_id: int, owner_id: int) -> Folder:
        folder = self._folder_repo.get_active(folder_id)
        return ensure_owned_resource(folder, owner_id, resource_name="Folder")

    def _ensure_no_folder_cycle(
        self, folder_id: int, new_parent_id: Optional[int], owner_id: int
    ) -> None:
        """Prevent moving a folder into itself or any of its descendants."""
        if new_parent_id is None:
            return
        if new_parent_id == folder_id:
            raise BadRequestError("Folder cannot be moved into itself")

        all_folders = self._folder_repo.list_all_active_by_owner(owner_id)
        parent_map = {f.id: f.parent_id for f in all_folders}

        visited = {folder_id}
        cursor = new_parent_id
        while cursor is not None:
            if cursor in visited:
                raise BadRequestError("Cannot move a folder into one of its subfolders")
            visited.add(cursor)
            cursor = parent_map.get(cursor)

    def create_folder(self, folder_data: FolderCreate, owner_id: int) -> Dict[str, Any]:
        if folder_data.parent_id is not None:
            self._get_owned_active_folder(folder_data.parent_id, owner_id)

        if self._folder_repo.check_name_exists(
            folder_data.name, owner_id, folder_data.parent_id
        ):
            raise ConflictError(
                f"Folder '{folder_data.name}' already exists in this location"
            )

        folder = self._folder_repo.create_folder(folder_data, owner_id)
        return {
            "message": f"Folder '{folder.name}' created successfully",
            "folder": _to_folder_response(folder, document_count=0, subfolder_count=0),
        }

    def list_user_folders(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        parent_id: Optional[int] = None,
    ) -> FolderListResponse:
        if parent_id is not None:
            self._get_owned_active_folder(parent_id, owner_id)

        folders = self._folder_repo.list_by_owner(
            owner_id, skip, limit, parent_id=parent_id
        )
        total = self._folder_repo.count_by_owner(owner_id, parent_id=parent_id)

        folder_ids = [f.id for f in folders]
        doc_counts = self._folder_repo.get_document_counts_by_folder(
            owner_id, folder_ids, is_deleted=False
        )
        sub_counts = self._folder_repo.get_subfolder_counts_by_parent(
            owner_id, folder_ids, is_deleted=False
        )

        items = [
            _to_folder_response(
                folder,
                document_count=doc_counts.get(folder.id, 0),
                subfolder_count=sub_counts.get(folder.id, 0),
            )
            for folder in folders
        ]
        return FolderListResponse(total=total, items=items)

    def get_folder_tree(self, owner_id: int) -> FolderTreeResponse:
        """Build complete folder tree in constant SQL queries (O(N) in memory)."""
        all_folders = self._folder_repo.list_all_active_by_owner(owner_id)
        doc_counts = self._folder_repo.get_document_counts_by_folder(
            owner_id, is_deleted=False
        )
        children_map: Dict[Optional[int], List[Folder]] = defaultdict(list)

        for folder in all_folders:
            children_map[folder.parent_id].append(folder)

        def build_node(folder: Folder, visited: set) -> FolderTreeNode:
            visited.add(folder.id)
            child_folders = [
                c for c in children_map.get(folder.id, []) if c.id not in visited
            ]
            children_nodes = [build_node(child, visited) for child in child_folders]
            return FolderTreeNode(
                id=folder.id,
                name=folder.name,
                description=folder.description,
                parent_id=folder.parent_id,
                document_count=doc_counts.get(folder.id, 0),
                subfolder_count=len(children_nodes),
                children=children_nodes,
                created_at=folder.created_at,
            )

        root_folders = children_map.get(None, [])
        tree = [build_node(root, set()) for root in root_folders]
        return FolderTreeResponse(total=len(all_folders), tree=tree)

    def get_folder_details(self, folder_id: int, owner_id: int) -> FolderResponse:
        folder = self._get_owned_active_folder(folder_id, owner_id)
        doc_counts = self._folder_repo.get_document_counts_by_folder(
            owner_id, [folder_id], is_deleted=False
        )
        sub_counts = self._folder_repo.get_subfolder_counts_by_parent(
            owner_id, [folder_id], is_deleted=False
        )
        return _to_folder_response(
            folder,
            document_count=doc_counts.get(folder_id, 0),
            subfolder_count=sub_counts.get(folder_id, 0),
        )

    def update_folder(
        self,
        folder_id: int,
        folder_update: FolderUpdate,
        owner_id: int,
    ) -> Dict[str, Any]:
        folder = self._get_owned_active_folder(folder_id, owner_id)

        update_fields = folder_update.model_dump(exclude_unset=True)
        target_parent_id = folder.parent_id
        if "parent_id" in update_fields:
            raw_parent = update_fields["parent_id"]
            target_parent_id = None if raw_parent in (None, 0) else raw_parent
            if target_parent_id is not None:
                self._get_owned_active_folder(target_parent_id, owner_id)
                self._ensure_no_folder_cycle(folder_id, target_parent_id, owner_id)

        target_name = update_fields.get("name", folder.name)
        if (
            "name" in update_fields or "parent_id" in update_fields
        ) and self._folder_repo.check_name_exists(
            target_name,
            owner_id,
            target_parent_id,
            exclude_folder_id=folder_id,
        ):
            raise ConflictError(
                f"Folder '{target_name}' already exists in the target location"
            )

        old_name = folder.name
        updated = self._folder_repo.update_folder(folder, folder_update)
        doc_counts = self._folder_repo.get_document_counts_by_folder(
            owner_id, [folder_id], is_deleted=False
        )
        sub_counts = self._folder_repo.get_subfolder_counts_by_parent(
            owner_id, [folder_id], is_deleted=False
        )

        return {
            "message": f"Folder '{old_name}' updated to '{updated.name}'",
            "folder": _to_folder_response(
                updated,
                document_count=doc_counts.get(folder_id, 0),
                subfolder_count=sub_counts.get(folder_id, 0),
            ),
        }

    def delete_folder(
        self,
        folder_id: int,
        owner_id: int,
        hard_delete: bool = False,
    ) -> Dict[str, Any]:
        folder = self._get_owned_active_folder(folder_id, owner_id)
        folder_name = folder.name

        if hard_delete:
            docs = self._document_repo.list_in_folders([folder_id], owner_id=owner_id)
            file_paths = [doc.file_path for doc in docs if doc.file_path]
            self._folder_repo.delete(folder)
            for path in file_paths:
                delete_file(path)
            return {
                "message": f"Folder '{folder_name}' permanently deleted",
                "folder_id": folder_id,
                "deleted_at": utc_now().isoformat(),
                "type": "hard_delete",
            }

        # Atomic soft-delete of folder + its active documents in one commit
        self._folder_repo.soft_delete(folder, commit=False)
        docs = self._document_repo.list_in_folders(
            [folder_id], owner_id=owner_id, is_deleted=False
        )
        for doc in docs:
            self._document_repo.soft_delete(doc, commit=False)
        self._folder_repo.commit()
        self._folder_repo.refresh(folder)

        return {
            "message": f"Folder '{folder_name}' moved to trash",
            "folder_id": folder_id,
            "deleted_at": (
                folder.deleted_at.isoformat() if folder.deleted_at else utc_now().isoformat()
            ),
            "type": "soft_delete",
            "documents_affected": len(docs),
        }

    def restore_folder(self, folder_id: int, owner_id: int) -> Dict[str, Any]:
        folder = ensure_owned_resource(
            self._folder_repo.get_by_id(folder_id), owner_id, resource_name="Folder"
        )
        if not folder.is_deleted:
            raise NotFoundError("Folder not found in trash")

        # Atomic restore of folder + its trashed documents in one commit
        self._folder_repo.restore(folder, commit=False)
        docs = self._document_repo.list_in_folders(
            [folder_id], owner_id=owner_id, is_deleted=True
        )
        for doc in docs:
            self._document_repo.restore(doc, commit=False)
        self._folder_repo.commit()

        return {
            "message": f"Folder '{folder.name}' restored from trash",
            "folder_id": folder_id,
            "restored_at": utc_now().isoformat(),
            "documents_restored": len(docs),
        }

    def list_user_trash_folders(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> FolderTrashResponse:
        folders = self._folder_repo.list_trash_by_owner(owner_id, skip, limit)
        total = self._folder_repo.count_trash_by_owner(owner_id)

        folder_ids = [f.id for f in folders]
        doc_counts = self._folder_repo.get_document_counts_by_folder(
            owner_id, folder_ids, is_deleted=True
        )
        sub_counts = self._folder_repo.get_subfolder_counts_by_parent(
            owner_id, folder_ids, is_deleted=True
        )

        items = [
            _to_folder_response(
                folder,
                document_count=doc_counts.get(folder.id, 0),
                subfolder_count=sub_counts.get(folder.id, 0),
            )
            for folder in folders
        ]
        return FolderTrashResponse(total=total, items=items)

    def move_folder(
        self,
        folder_id: int,
        move_data: FolderMove,
        owner_id: int,
    ) -> Dict[str, Any]:
        folder = self._get_owned_active_folder(folder_id, owner_id)
        new_parent_id = move_data.new_parent_id
        target_parent = (
            self._get_owned_active_folder(new_parent_id, owner_id)
            if new_parent_id is not None
            else None
        )
        self._ensure_no_folder_cycle(folder_id, new_parent_id, owner_id)

        if self._folder_repo.check_name_exists(
            folder.name, owner_id, new_parent_id, exclude_folder_id=folder_id
        ):
            raise ConflictError(f"Folder '{folder.name}' already exists in destination")

        old_parent_id = folder.parent_id
        self._folder_repo.update_folder(folder, FolderUpdate(parent_id=new_parent_id or 0))
        target_name = target_parent.name if target_parent else "Root"

        return {
            "message": f"Folder '{folder.name}' moved to '{target_name}'",
            "folder_id": folder_id,
            "old_parent_id": old_parent_id,
            "new_parent_id": new_parent_id,
            "moved_at": utc_now().isoformat(),
        }

    def cleanup_expired_folders(
        self,
        *,
        owner_id: Optional[int] = None,
        days: int = DEFAULT_TRASH_RETENTION_DAYS,
    ) -> Dict[str, Any]:
        """Permanently delete expired trash folders (scoped to owner_id when provided)."""
        expired_folders = self._folder_repo.list_expired(days=days, owner_id=owner_id)
        folder_ids = [f.id for f in expired_folders]
        docs = self._document_repo.list_in_folders(folder_ids, owner_id=owner_id)
        file_paths = [doc.file_path for doc in docs if doc.file_path]

        for folder in expired_folders:
            self._folder_repo.delete(folder, commit=False)

        if expired_folders:
            self._folder_repo.commit()
            for path in file_paths:
                delete_file(path)

        return {
            "message": f"Deleted {len(expired_folders)} expired folders",
            "deleted_count": len(expired_folders),
            "expiry_days": days,
            "cleanup_at": utc_now().isoformat(),
        }
