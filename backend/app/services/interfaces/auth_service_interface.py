"""Authentication service contract."""

from abc import ABC, abstractmethod
from typing import Optional

from models.user import User


class AuthServiceInterface(ABC):
    @abstractmethod
    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        raise NotImplementedError

    @abstractmethod
    def login_for_access_token(self, user: User) -> str:
        raise NotImplementedError
