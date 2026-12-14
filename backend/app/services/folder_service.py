"""Folder management business logic with recursive subtree delete/restore & cycle detection."""

from collections import deque
from typing import Any, Dict, List, Optional

from core.constants import (
    DEFAULT_LIMIT,
    DEFAULT_SKIP,
    DEFAULT_TRASH_RETENTION_DAYS,
    MAX_TRASH_RETENTION_DAYS,
    TRASH_EMPTY_BATCH_SIZE,
)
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
from utils.datetime_utils import to_utc, utc_now
from utils.file_handler import delete_file
from utils.folder_tree import build_children_map, collect_subtree_folders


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

    def _collect_subtree_folders(self, root_folder_id: int, owner_id: int) -> List[Folder]:
        """Return root folder and all recursive descendant folders owned by owner_id."""
        all_folders = self._folder_repo.list_all_by_owner(owner_id)
        return collect_subtree_folders(root_folder_id, all_folders)

    def _lock_and_validate_reparent(
        self, folder_id: int, new_parent_id: Optional[int], owner_id: int
    ) -> tuple[Folder, Optional[Folder]]:
        """
        Lock all active folders for owner_id BEFORE validating target parent and cycles
        to prevent TOCTOU races and stale identity-map reads.
        """
        all_folders = self._folder_repo.list_all_active_by_owner(
            owner_id, for_update=True
        )
        by_id = {f.id: f for f in all_folders}
        folder = by_id.get(folder_id)
        if folder is None:
            # Distinguish 403 vs 404 when folder exists but belongs to another user
            existing = self._folder_repo.get_active(folder_id)
            ensure_owned_resource(existing, owner_id, resource_name="Folder")
            raise NotFoundError("Folder not found")

        target_parent: Optional[Folder] = None
        if new_parent_id is not None:
            if new_parent_id == folder_id:
                raise BadRequestError("Folder cannot be moved into itself")
            target_parent = by_id.get(new_parent_id)
            if target_parent is None:
                existing_parent = self._folder_repo.get_active(new_parent_id)
                ensure_owned_resource(existing_parent, owner_id, resource_name="Folder")
                raise NotFoundError("Folder not found")

            parent_map = {f.id: f.parent_id for f in all_folders}
            visited = {folder_id}
            cursor: Optional[int] = new_parent_id
            while cursor is not None:
                if cursor in visited:
                    raise BadRequestError("Cannot move a folder into one of its subfolders")
                visited.add(cursor)
                cursor = parent_map.get(cursor)

        return folder, target_parent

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
        children_map = build_children_map(all_folders)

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
        update_fields = folder_update.model_dump(exclude_unset=True)
        if "parent_id" in update_fields:
            raw_parent = update_fields["parent_id"]
            target_parent_id = None if raw_parent in (None, 0) else raw_parent
            folder, _ = self._lock_and_validate_reparent(
                folder_id, target_parent_id, owner_id
            )
        else:
            folder = self._get_owned_active_folder(folder_id, owner_id)
            target_parent_id = folder.parent_id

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
        if hard_delete:
            folder = ensure_owned_resource(
                self._folder_repo.get_by_id(folder_id), owner_id, resource_name="Folder"
            )
            folder_name = folder.name
            subtree_folders = self._collect_subtree_folders(folder_id, owner_id)
            subtree_ids = [f.id for f in subtree_folders] or [folder_id]
            docs = self._document_repo.list_in_folders(subtree_ids, owner_id=owner_id)
            file_paths = [doc.file_path for doc in docs if doc.file_path]

            # Bulk SQL delete avoids recursive ORM lazy-loading cascade storms and handles cycles safely
            try:
                self._document_repo.bulk_hard_delete_by_folder_ids(
                    subtree_ids, owner_id=owner_id, commit=False
                )
                self._folder_repo.bulk_hard_delete_by_ids(
                    subtree_ids, owner_id=owner_id, commit=False
                )
                self._folder_repo.commit()
            except Exception:
                self._folder_repo.rollback()
                raise
            for path in set(file_paths):
                delete_file(path)

            return {
                "message": f"Folder '{folder_name}' permanently deleted",
                "folder_id": folder_id,
                "deleted_at": utc_now().isoformat(),
                "type": "hard_delete",
                "subfolders_affected": max(len(subtree_ids) - 1, 0),
                "documents_affected": len(docs),
            }

        folder = self._get_owned_active_folder(folder_id, owner_id)
        folder_name = folder.name
        deleted_ts = utc_now()

        subtree_folders = [
            f for f in self._collect_subtree_folders(folder_id, owner_id) if not f.is_deleted
        ]
        subtree_ids = [f.id for f in subtree_folders] or [folder_id]

        try:
            self._folder_repo.bulk_soft_delete_by_ids(
                subtree_ids, owner_id=owner_id, deleted_at=deleted_ts, commit=False
            )

            docs = self._document_repo.list_in_folders(
                subtree_ids, owner_id=owner_id, is_deleted=False
            )
            if docs:
                self._document_repo.bulk_soft_delete_by_ids(
                    [doc.id for doc in docs],
                    owner_id=owner_id,
                    deleted_at=deleted_ts,
                    commit=False,
                )

            self._folder_repo.commit()
        except Exception:
            self._folder_repo.rollback()
            raise

        return {
            "message": f"Folder '{folder_name}' moved to trash",
            "folder_id": folder_id,
            "deleted_at": deleted_ts.isoformat(),
            "type": "soft_delete",
            "subfolders_affected": max(len(subtree_folders) - 1, 0),
            "documents_affected": len(docs),
        }

    def restore_folder(self, folder_id: int, owner_id: int) -> Dict[str, Any]:
        folder = ensure_owned_resource(
            self._folder_repo.get_by_id(folder_id), owner_id, resource_name="Folder"
        )
        if not folder.is_deleted:
            raise NotFoundError("Folder not found in trash")

        # Verify parent folder is active; otherwise detach to root so restored folder stays visible
        target_parent_id = folder.parent_id
        if target_parent_id is not None:
            parent_folder = self._folder_repo.get_active(target_parent_id)
            if parent_folder is None or parent_folder.owner_id != owner_id:
                target_parent_id = None

        if self._folder_repo.check_name_exists(
            folder.name, owner_id, target_parent_id, exclude_folder_id=folder_id
        ):
            raise ConflictError(
                f"Folder '{folder.name}' already exists in the restore destination"
            )

        folder_name = folder.name
        root_deleted_ts = to_utc(folder.deleted_at) if folder.deleted_at else None

        all_folders = self._folder_repo.list_all_by_owner(owner_id)
        children_map = build_children_map(all_folders)

        # BFS strictly from root; only descend into children of actually-restored parents
        # to prevent creating invisible active grandchildren under a still-trashed parent.
        restored_folder_ids: List[int] = []
        child_folder_ids_to_restore: List[int] = []
        visited = set()
        queue = deque([folder])
        while queue:
            current = queue.popleft()
            if current.id in visited:
                continue
            visited.add(current.id)
            if not current.is_deleted:
                continue
            within_batch = (
                current.id == folder_id
                or root_deleted_ts is None
                or (
                    current.deleted_at is not None
                    and abs((to_utc(current.deleted_at) - root_deleted_ts).total_seconds()) <= 2
                )
            )
            if not within_batch:
                continue
            if current.id == folder_id:
                self._folder_repo.restore(
                    current, parent_id=target_parent_id, set_parent=True, commit=False
                )
            else:
                child_folder_ids_to_restore.append(current.id)
            restored_folder_ids.append(current.id)
            for child in children_map.get(current.id, []):
                if child.id not in visited:
                    queue.append(child)

        if child_folder_ids_to_restore:
            self._folder_repo.bulk_restore_by_ids(
                child_folder_ids_to_restore, owner_id=owner_id, commit=False
            )

        docs = self._document_repo.list_in_folders(
            restored_folder_ids, owner_id=owner_id, is_deleted=True
        )
        doc_ids_to_restore = [
            doc.id
            for doc in docs
            if root_deleted_ts is None
            or (
                doc.deleted_at is not None
                and abs((to_utc(doc.deleted_at) - root_deleted_ts).total_seconds()) <= 2
            )
        ]
        restored_docs = (
            self._document_repo.bulk_restore_by_ids(
                doc_ids_to_restore, owner_id=owner_id, commit=False
            )
            if doc_ids_to_restore
            else 0
        )

        self._folder_repo.commit()

        return {
            "message": f"Folder '{folder_name}' restored from trash",
            "folder_id": folder_id,
            "parent_id": target_parent_id,
            "restored_at": utc_now().isoformat(),
            "subfolders_restored": max(len(restored_folder_ids) - 1, 0),
            "documents_restored": restored_docs,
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
        new_parent_id = move_data.new_parent_id
        folder, target_parent = self._lock_and_validate_reparent(
            folder_id, new_parent_id, owner_id
        )

        if self._folder_repo.check_name_exists(
            folder.name, owner_id, new_parent_id, exclude_folder_id=folder_id
        ):
            raise ConflictError(f"Folder '{folder.name}' already exists in destination")

        old_parent_id = folder.parent_id
        folder_name = folder.name
        target_name = target_parent.name if target_parent else "Root"
        self._folder_repo.update_folder(folder, FolderUpdate(parent_id=new_parent_id or 0))

        return {
            "message": f"Folder '{folder_name}' moved to '{target_name}'",
            "folder_id": folder_id,
            "old_parent_id": old_parent_id,
            "new_parent_id": new_parent_id,
            "moved_at": utc_now().isoformat(),
        }

    def cleanup_expired_folders(
        self,
        *,
        owner_id: int,
        days: int = DEFAULT_TRASH_RETENTION_DAYS,
    ) -> Dict[str, Any]:
        """Permanently delete expired trash folders for owner_id and all nested physical files."""
        safe_days = max(1, min(int(days), MAX_TRASH_RETENTION_DAYS))
        expired_folders = self._folder_repo.list_expired(
            days=safe_days, owner_id=owner_id, limit=TRASH_EMPTY_BATCH_SIZE
        )
        if not expired_folders:
            return {
                "message": "Deleted 0 expired folders",
                "deleted_count": 0,
                "expiry_days": safe_days,
                "cleanup_at": utc_now().isoformat(),
            }

        owner_folders = self._folder_repo.list_all_by_owner(owner_id)
        all_folder_ids = set()
        for folder in expired_folders:
            subtree = collect_subtree_folders(folder.id, owner_folders)
            for node in subtree:
                all_folder_ids.add(node.id)
            all_folder_ids.add(folder.id)

        docs = self._document_repo.list_in_folders(list(all_folder_ids), owner_id=owner_id)
        file_paths = [doc.file_path for doc in docs if doc.file_path]

        self._document_repo.bulk_hard_delete_by_folder_ids(
            list(all_folder_ids), owner_id=owner_id, commit=False
        )
        deleted_count = self._folder_repo.bulk_hard_delete_by_ids(
            list(all_folder_ids), owner_id=owner_id, commit=False
        )
        self._folder_repo.commit()
        for path in set(file_paths):
            delete_file(path)

        return {
            "message": f"Deleted {deleted_count} expired folders",
            "deleted_count": deleted_count,
            "expiry_days": safe_days,
            "cleanup_at": utc_now().isoformat(),
        }
