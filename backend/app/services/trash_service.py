"""Trash bulk permanent deletion business logic (batch DB lookup + safe post-commit disk cleanup)."""

import logging
from typing import List

from core.constants import TrashItemType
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

logger = logging.getLogger(__name__)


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
        Physical files are removed only after DB commit succeeds to prevent data loss on rollback.
        """
        doc_ids = [
            item.id
            for item in delete_request.items
            if item.type == TrashItemType.DOCUMENT.value
        ]
        folder_ids = [
            item.id
            for item in delete_request.items
            if item.type == TrashItemType.FOLDER.value
        ]

        found_docs = self._document_repo.get_trash_by_ids(doc_ids, owner_id)
        found_folders = self._folder_repo.get_trash_by_ids(folder_ids, owner_id)

        deleted_items: List[DeletedItemInfo] = []
        failed_items: List[FailedItemInfo] = []
        file_paths_to_remove: List[str] = []
        processed_keys = set()

        for item in delete_request.items:
            key = (item.type, item.id)
            if key in processed_keys:
                continue
            processed_keys.add(key)

            if item.type == TrashItemType.DOCUMENT.value:
                doc = found_docs.get(item.id)
                if doc is None:
                    failed_items.append(
                        FailedItemInfo(
                            id=item.id,
                            type=item.type,
                            reason="Document not found in trash or access denied",
                        )
                    )
                    continue
                if doc.file_path:
                    file_paths_to_remove.append(doc.file_path)
                deleted_items.append(
                    DeletedItemInfo(
                        id=doc.id,
                        type="document",
                        name=doc.original_name,
                        deleted_at=doc.deleted_at or utc_now(),
                    )
                )
                self._document_repo.delete(doc, commit=False)

            elif item.type == TrashItemType.FOLDER.value:
                folder = found_folders.get(item.id)
                if folder is None:
                    failed_items.append(
                        FailedItemInfo(
                            id=item.id,
                            type=item.type,
                            reason="Folder not found in trash or access denied",
                        )
                    )
                    continue
                deleted_items.append(
                    DeletedItemInfo(
                        id=folder.id,
                        type="folder",
                        name=folder.name,
                        deleted_at=folder.deleted_at or utc_now(),
                    )
                )
                self._folder_repo.delete(folder, commit=False)

        if found_folders:
            nested_docs = self._document_repo.list_in_folders(
                list(found_folders.keys()), owner_id=owner_id
            )
            file_paths_to_remove.extend(
                doc.file_path for doc in nested_docs if doc.file_path
            )

        if deleted_items:
            self._document_repo.commit()
            for path in set(file_paths_to_remove):
                delete_file(path)

        total_requested = len(delete_request.items)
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
