"""Trash bulk permanent deletion and empty-trash logic with recursive file cleanup."""

import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Set

from core.constants import TRASH_EMPTY_BATCH_SIZE, TrashItemType
from repositories.interfaces.document_repository_interface import DocumentRepositoryInterface
from repositories.interfaces.folder_repository_interface import FolderRepositoryInterface
from schemas.trash import (
    BulkHardDeleteRequest,
    BulkHardDeleteResponse,
    DeletedItemInfo,
    FailedItemInfo,
)
from services.interfaces.trash_service_interface import TrashServiceInterface
from utils.datetime_utils import utc_now
from utils.file_handler import delete_file
from utils.folder_tree import expand_descendant_folder_ids

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class _FolderRef:
    """Detached folder (id, parent_id) snapshot safe to use across session commits."""

    id: int
    parent_id: Optional[int]


class TrashService(TrashServiceInterface):
    def __init__(
        self,
        document_repo: DocumentRepositoryInterface,
        folder_repo: FolderRepositoryInterface,
    ) -> None:
        self._document_repo = document_repo
        self._folder_repo = folder_repo

    def bulk_hard_delete_trash_items(
        self,
        owner_id: int,
        delete_request: BulkHardDeleteRequest,
    ) -> BulkHardDeleteResponse:
        """
        Permanently delete documents and folders from trash in a single DB transaction.
        Uses cycle-safe bulk SQL deletes (no N+1 ORM cascade queries) and removes physical
        files only after DB commit succeeds.
        """
        # Deduplicate requested items up front so counts remain exact
        unique_items = []
        seen_keys = set()
        for item in delete_request.items:
            key = (item.type, item.id)
            if key not in seen_keys:
                seen_keys.add(key)
                unique_items.append(item)

        doc_ids = [item.id for item in unique_items if item.type == TrashItemType.DOCUMENT]
        folder_ids = [item.id for item in unique_items if item.type == TrashItemType.FOLDER]

        found_docs = self._document_repo.get_trash_by_ids(doc_ids, owner_id)
        found_folders = self._folder_repo.get_trash_by_ids(folder_ids, owner_id)

        all_owner_folders = (
            self._folder_repo.list_all_by_owner(owner_id) if found_folders else []
        )
        expanded_folder_ids = expand_descendant_folder_ids(
            found_folders.keys(), all_owner_folders
        )

        file_paths_to_remove: List[str] = []
        if expanded_folder_ids:
            nested_docs = self._document_repo.list_in_folders(
                list(expanded_folder_ids), owner_id=owner_id
            )
            file_paths_to_remove.extend(
                doc.file_path for doc in nested_docs if doc.file_path
            )

        deleted_items: List[DeletedItemInfo] = []
        failed_items: List[FailedItemInfo] = []
        standalone_doc_ids_to_delete: List[int] = []

        for item in unique_items:
            if item.type == TrashItemType.DOCUMENT:
                doc = found_docs.get(item.id)
                if doc is None:
                    failed_items.append(
                        FailedItemInfo(
                            id=item.id,
                            type=item.type.value,
                            reason="Document not found in trash or access denied",
                        )
                    )
                    continue
                if doc.file_path:
                    file_paths_to_remove.append(doc.file_path)
                deleted_items.append(
                    DeletedItemInfo(
                        id=doc.id,
                        type=TrashItemType.DOCUMENT,
                        name=doc.original_name,
                        deleted_at=doc.deleted_at or utc_now(),
                    )
                )
                if doc.folder_id not in expanded_folder_ids:
                    standalone_doc_ids_to_delete.append(doc.id)

            elif item.type == TrashItemType.FOLDER:
                folder = found_folders.get(item.id)
                if folder is None:
                    failed_items.append(
                        FailedItemInfo(
                            id=item.id,
                            type=item.type.value,
                            reason="Folder not found in trash or access denied",
                        )
                    )
                    continue
                deleted_items.append(
                    DeletedItemInfo(
                        id=folder.id,
                        type=TrashItemType.FOLDER,
                        name=folder.name,
                        deleted_at=folder.deleted_at or utc_now(),
                    )
                )

        if deleted_items:
            try:
                if expanded_folder_ids:
                    self._document_repo.bulk_hard_delete_by_folder_ids(
                        list(expanded_folder_ids), owner_id=owner_id, commit=False
                    )
                if standalone_doc_ids_to_delete:
                    self._document_repo.bulk_hard_delete_by_ids(
                        standalone_doc_ids_to_delete, owner_id=owner_id, commit=False
                    )
                if expanded_folder_ids:
                    self._folder_repo.bulk_hard_delete_by_ids(
                        list(expanded_folder_ids), owner_id=owner_id, commit=False
                    )
                self._document_repo.commit()
            except Exception:
                self._document_repo.rollback()
                raise
            for path in set(file_paths_to_remove):
                delete_file(path)

        total_requested = len(unique_items)
        total_deleted = len(deleted_items)
        total_failed = len(failed_items)

        if total_deleted == total_requested:
            message = f"Permanently deleted all {total_deleted} items from trash"
        elif total_deleted > 0:
            message = f"Permanently deleted {total_deleted}/{total_requested} items from trash"
        else:
            message = "No items were deleted"

        return BulkHardDeleteResponse(
            message=message,
            total_requested=total_requested,
            successfully_deleted=total_deleted,
            failed_to_delete=total_failed,
            deleted_items=deleted_items,
            failed_items=failed_items,
            operation_completed_at=utc_now(),
        )

    def empty_trash(self, owner_id: int) -> Dict[str, Any]:
        """Permanently delete every trashed folder and document owned by owner_id in bounded batches."""
        deleted_folder_ids: Set[int] = set()
        deleted_doc_ids: Set[int] = set()
        all_owner_folders = [
            _FolderRef(id=f.id, parent_id=f.parent_id)
            for f in self._folder_repo.list_all_by_owner(owner_id)
        ]

        while True:
            trashed_folders = self._folder_repo.list_trash_by_owner(
                owner_id, skip=0, limit=TRASH_EMPTY_BATCH_SIZE
            )
            trashed_docs = self._document_repo.list_trash_by_owner(
                owner_id, skip=0, limit=TRASH_EMPTY_BATCH_SIZE
            )
            if not trashed_folders and not trashed_docs:
                break

            trashed_folder_ids = {f.id for f in trashed_folders}
            expanded_folder_ids = expand_descendant_folder_ids(
                trashed_folder_ids, all_owner_folders
            )

            batch_trashed_doc_ids = [d.id for d in trashed_docs]
            batch_paths: List[str] = [d.file_path for d in trashed_docs if d.file_path]
            batch_nested_doc_ids: List[int] = []
            if expanded_folder_ids:
                nested_docs = self._document_repo.list_in_folders(
                    list(expanded_folder_ids), owner_id=owner_id
                )
                batch_nested_doc_ids = [d.id for d in nested_docs]
                batch_paths.extend(d.file_path for d in nested_docs if d.file_path)

            standalone_doc_ids = [
                doc.id for doc in trashed_docs if doc.folder_id not in expanded_folder_ids
            ]

            deleted_count = 0
            try:
                if expanded_folder_ids:
                    deleted_count += self._document_repo.bulk_hard_delete_by_folder_ids(
                        list(expanded_folder_ids), owner_id=owner_id, commit=False
                    )
                if standalone_doc_ids:
                    deleted_count += self._document_repo.bulk_hard_delete_by_ids(
                        standalone_doc_ids, owner_id=owner_id, commit=False
                    )
                if expanded_folder_ids:
                    deleted_count += self._folder_repo.bulk_hard_delete_by_ids(
                        list(expanded_folder_ids), owner_id=owner_id, commit=False
                    )

                if deleted_count == 0:
                    self._document_repo.rollback()
                    break

                self._document_repo.commit()
            except Exception:
                self._document_repo.rollback()
                raise
            # Clean up disk files immediately after each committed batch so mid-run failures
            # cannot orphan files from already-committed batches.
            for path in set(batch_paths):
                delete_file(path)

            deleted_folder_ids.update(expanded_folder_ids)
            deleted_doc_ids.update(batch_trashed_doc_ids)
            deleted_doc_ids.update(batch_nested_doc_ids)
            if expanded_folder_ids:
                all_owner_folders = [
                    f for f in all_owner_folders if f.id not in expanded_folder_ids
                ]

        return {
            "message": "Trash emptied successfully",
            "deleted_folders": len(deleted_folder_ids),
            "deleted_documents": len(deleted_doc_ids),
            "emptied_at": utc_now().isoformat(),
        }
