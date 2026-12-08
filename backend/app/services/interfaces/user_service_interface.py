"""User service contract."""

from abc import ABC, abstractmethod
from typing import List, Optional

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.user import User
from schemas.user import UserCreate, UserUpdate


class UserServiceInterface(ABC):
    @abstractmethod
    def create_user(self, user: UserCreate) -> User:
        raise NotImplementedError

    @abstractmethod
    def get_user(self, user_id: int) -> Optional[User]:
        raise NotImplementedError

    @abstractmethod
    def get_user_by_email(self, email: str) -> Optional[User]:
        raise NotImplementedError

    @abstractmethod
    def list_users(
        self, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT
    ) -> List[User]:
        raise NotImplementedError

    @abstractmethod
    def update_user(self, current_user: User, user_update: UserUpdate) -> User:
        raise NotImplementedError
