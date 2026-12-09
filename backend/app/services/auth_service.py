"""Authentication business logic with refresh tokens, logout revocation, and password updates."""

from typing import Dict, Optional

from core.constants import TOKEN_TYPE_BEARER
from core.exceptions import BadRequestError, UnauthorizedError
from core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    revoke_token_payload,
    verify_password,
)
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

    def login_for_tokens(self, user: User) -> Dict[str, str]:
        """Issue both access and refresh tokens for an authenticated user."""
        access_token = create_access_token(data={"sub": str(user.id)})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": TOKEN_TYPE_BEARER,
        }

    def refresh_tokens(self, refresh_token: str) -> Dict[str, str]:
        """Rotate a valid refresh token for a fresh access/refresh token pair."""
        payload = decode_token(refresh_token, expected_type="refresh")
        if payload is None or "sub" not in payload:
            raise UnauthorizedError("Invalid or expired refresh token")

        try:
            user_id = int(payload["sub"])
        except (TypeError, ValueError) as exc:
            raise UnauthorizedError("Invalid refresh token subject") from exc

        user = self._user_repo.get_by_id(user_id)
        if user is None:
            raise UnauthorizedError("User no longer exists")

        revoke_token_payload(payload)
        return self.login_for_tokens(user)

    def logout(self, access_token: str, refresh_token: Optional[str] = None) -> None:
        """Revoke active access token (and optional refresh token)."""
        access_payload = decode_token(access_token, expected_type="access")
        if access_payload:
            revoke_token_payload(access_payload)
        if refresh_token:
            refresh_payload = decode_token(refresh_token, expected_type="refresh")
            if refresh_payload:
                revoke_token_payload(refresh_payload)

    def change_password(
        self, user: User, current_password: str, new_password: str
    ) -> None:
        if not verify_password(current_password, user.hashed_password):
            raise BadRequestError("Current password is incorrect")
        if current_password == new_password:
            raise BadRequestError("New password must differ from current password")
        self._user_repo.update_user(
            user, {"hashed_password": get_password_hash(new_password)}
        )
