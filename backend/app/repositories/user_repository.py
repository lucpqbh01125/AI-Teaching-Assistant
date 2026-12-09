"""SQLAlchemy implementation of UserRepositoryInterface."""

from typing import Any, Dict, List, Optional, Sequence

from sqlalchemy.orm import Session

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.user import User
from repositories.base_repository import BaseRepository
from repositories.interfaces.user_repository_interface import UserRepositoryInterface


class UserRepository(BaseRepository[User], UserRepositoryInterface):
    def __init__(self, db: Session) -> None:
        super().__init__(db, User)

    def get_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email).first()

    def get_by_ids(self, user_ids: Sequence[int]) -> Dict[int, User]:
        if not user_ids:
            return {}
        rows = self.db.query(User).filter(User.id.in_(list(set(user_ids)))).all()
        return {user.id: user for user in rows}

    def list_users(self, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT) -> List[User]:
        return self.list_all(skip=skip, limit=limit)

    def create_user(self, *, name: str, email: str, hashed_password: str) -> User:
        db_user = User(name=name, email=email, hashed_password=hashed_password)
        return self.add(db_user, commit=True)

    _UPDATABLE_FIELDS = frozenset(
        {
            "name",
            "email",
            "role",
            "phone",
            "department",
            "institution",
            "bio",
            "preferences",
            "hashed_password",
            "token_version",
        }
    )

    def update_user(self, user: User, update_data: Dict[str, Any]) -> User:
        for field, value in update_data.items():
            if field in self._UPDATABLE_FIELDS:
                setattr(user, field, value)
        self.db.commit()
        self.db.refresh(user)
        return user
