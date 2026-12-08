"""Authentication business logic."""

from typing import Optional

from core.security import create_access_token, verify_password
from models.user import User
from repositories.interfaces.user_repository_interface import UserRepositoryInterface
from services.interfaces.auth_service_interface import AuthServiceInterface


class AuthService(AuthServiceInterface):
    def __init__(self, user_repo: UserRepositoryInterface) -> None:
        self._user_repo = user_repo

    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate a user by email and password."""
        user = self._user_repo.get_by_email(email.strip().lower())
        if not user or not verify_password(password, user.hashed_password):
            return None
        return user

    def login_for_access_token(self, user: User) -> str:
        """Issue a signed JWT access token for an authenticated user."""
        return create_access_token(data={"sub": str(user.id)})
