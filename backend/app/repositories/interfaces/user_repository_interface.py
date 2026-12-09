"""User repository contract."""

from abc import abstractmethod
from typing import Any, Dict, List, Optional, Sequence

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.user import User
from repositories.interfaces.base_repository_interface import BaseRepositoryInterface


class UserRepositoryInterface(BaseRepositoryInterface[User]):
    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        raise NotImplementedError

    @abstractmethod
    def get_by_ids(self, user_ids: Sequence[int]) -> Dict[int, User]:
        raise NotImplementedError

    @abstractmethod
    def list_users(self, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT) -> List[User]:
        raise NotImplementedError

    @abstractmethod
    def create_user(self, *, name: str, email: str, hashed_password: str) -> User:
        raise NotImplementedError

    @abstractmethod
    def update_user(self, user: User, update_data: Dict[str, Any]) -> User:
        raise NotImplementedError
