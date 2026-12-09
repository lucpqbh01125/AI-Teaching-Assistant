"""User business logic (registration, profile metadata, and preferences updates)."""

from typing import List, Optional

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from core.exceptions import ConflictError
from core.security import get_password_hash
from models.user import DEFAULT_USER_PREFERENCES, User
from repositories.interfaces.user_repository_interface import UserRepositoryInterface
from schemas.user import UserCreate, UserUpdate
from services.interfaces.user_service_interface import UserServiceInterface


class UserService(UserServiceInterface):
    def __init__(self, user_repo: UserRepositoryInterface) -> None:
        self._user_repo = user_repo

    def create_user(self, user: UserCreate) -> User:
        if self._user_repo.get_by_email(user.email):
            raise ConflictError("Email is already registered")
        hashed_password = get_password_hash(user.password)
        return self._user_repo.create_user(
            name=user.name, email=user.email, hashed_password=hashed_password
        )

    def get_user(self, user_id: int) -> Optional[User]:
        return self._user_repo.get_by_id(user_id)

    def get_user_by_email(self, email: str) -> Optional[User]:
        return self._user_repo.get_by_email(email.strip().lower())

    def list_users(
        self, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT
    ) -> List[User]:
        return self._user_repo.list_users(skip=skip, limit=limit)

    def update_user(self, current_user: User, user_update: UserUpdate) -> User:
        update_data = user_update.model_dump(exclude_unset=True)
        if not update_data:
            return current_user

        new_email = update_data.get("email")
        if new_email and new_email != current_user.email:
            existing = self._user_repo.get_by_email(new_email)
            if existing and existing.id != current_user.id:
                raise ConflictError("Email is already in use")

        if "preferences" in update_data and isinstance(update_data["preferences"], dict):
            merged = dict(DEFAULT_USER_PREFERENCES)
            if isinstance(current_user.preferences, dict):
                merged.update(current_user.preferences)
            merged.update(update_data["preferences"])
            update_data["preferences"] = merged

        return self._user_repo.update_user(current_user, update_data)
