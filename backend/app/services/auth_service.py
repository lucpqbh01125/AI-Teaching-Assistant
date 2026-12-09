"""Authentication business logic with refresh tokens, logout revocation, and password updates."""

from typing import Dict, Optional

from core.constants import TOKEN_TYPE_ACCESS, TOKEN_TYPE_BEARER, TOKEN_TYPE_REFRESH
from core.exceptions import BadRequestError, UnauthorizedError
from core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    revoke_token_payload,
    revoke_token_payload_once,
    verify_password,
    verify_token_version,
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

    def login_for_tokens(self, user: User) -> Dict[str, str]:
        """Issue both access and refresh tokens stamped with the user's token_version."""
        token_version = int(getattr(user, "token_version", 1) or 1)
        claims = {"sub": str(user.id), "tv": token_version}
        access_token = create_access_token(data=claims)
        refresh_token = create_refresh_token(data=claims)
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": TOKEN_TYPE_BEARER,
        }

    def refresh_tokens(self, refresh_token: str) -> Dict[str, str]:
        """Atomically rotate a valid refresh token for a fresh access/refresh token pair."""
        payload = decode_token(refresh_token, expected_type=TOKEN_TYPE_REFRESH)
        if payload is None or "sub" not in payload:
            raise UnauthorizedError("Invalid or expired refresh token")

        try:
            user_id = int(payload["sub"])
        except (TypeError, ValueError) as exc:
            raise UnauthorizedError("Invalid refresh token subject") from exc

        user = self._user_repo.get_by_id(user_id)
        if user is None:
            raise UnauthorizedError("User no longer exists")

        if not verify_token_version(payload, user):
            raise UnauthorizedError("Refresh token has been invalidated")

        if not revoke_token_payload_once(payload):
            raise UnauthorizedError("Refresh token has already been used")

        return self.login_for_tokens(user)

    def logout(self, access_token: str, refresh_token: Optional[str] = None) -> None:
        """Validate and revoke caller's access token (and matching refresh token if owned by caller)."""
        access_payload = decode_token(access_token, expected_type=TOKEN_TYPE_ACCESS)
        if access_payload is None:
            raise UnauthorizedError("Invalid or expired access token")

        revoke_token_payload(access_payload)
        if refresh_token:
            refresh_payload = decode_token(refresh_token, expected_type=TOKEN_TYPE_REFRESH)
            if refresh_payload and refresh_payload.get("sub") == access_payload.get("sub"):
                revoke_token_payload(refresh_payload)

    def change_password(
        self, user: User, current_password: str, new_password: str
    ) -> None:
        if not verify_password(current_password, user.hashed_password):
            raise BadRequestError("Current password is incorrect")
        if current_password == new_password:
            raise BadRequestError("New password must differ from current password")
        next_version = int(getattr(user, "token_version", 1) or 1) + 1
        self._user_repo.update_user(
            user,
            {
                "hashed_password": get_password_hash(new_password),
                "token_version": next_version,
            },
        )
