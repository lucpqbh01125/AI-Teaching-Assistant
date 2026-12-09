"""Authentication service contract."""

from abc import ABC, abstractmethod
from typing import Dict, Optional

from models.user import User


class AuthServiceInterface(ABC):
    @abstractmethod
    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        raise NotImplementedError

    @abstractmethod
    def login_for_access_token(self, user: User) -> str:
        raise NotImplementedError

    @abstractmethod
    def login_for_tokens(self, user: User) -> Dict[str, str]:
        raise NotImplementedError

    @abstractmethod
    def refresh_tokens(self, refresh_token: str) -> Dict[str, str]:
        raise NotImplementedError

    @abstractmethod
    def logout(self, access_token: str, refresh_token: Optional[str] = None) -> None:
        raise NotImplementedError

    @abstractmethod
    def change_password(
        self, user: User, current_password: str, new_password: str
    ) -> None:
        raise NotImplementedError
