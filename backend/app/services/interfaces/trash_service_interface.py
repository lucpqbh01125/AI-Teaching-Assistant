"""Trash management service contract."""

from abc import ABC, abstractmethod
from typing import Any, Dict

from schemas.trash import BulkHardDeleteRequest, BulkHardDeleteResponse


class TrashServiceInterface(ABC):
    @abstractmethod
    def bulk_hard_delete_trash_items(
        self,
        owner_id: int,
        delete_request: BulkHardDeleteRequest,
    ) -> BulkHardDeleteResponse:
        raise NotImplementedError

    @abstractmethod
    def empty_trash(self, owner_id: int) -> Dict[str, Any]:
        raise NotImplementedError
