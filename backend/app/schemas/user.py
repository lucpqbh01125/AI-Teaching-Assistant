"""Pydantic schemas for User, Profile Preferences, and Authentication."""

import re
from typing import Any, Dict, Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

from core.constants import DEFAULT_USER_ROLE, FORBIDDEN_ROLE_TITLES

_FORBIDDEN_ROLE_PATTERN = re.compile(
    r"\b(" + "|".join(re.escape(role) for role in sorted(FORBIDDEN_ROLE_TITLES)) + r")\b",
    re.IGNORECASE,
)


class UserPreferencesUpdate(BaseModel):
    desktopReminders: Optional[bool] = None
    soundAlerts: Optional[bool] = None
    weeklyDigest: Optional[bool] = None
    theme: Optional[Literal["light", "dark", "system"]] = None
    language: Optional[Literal["vi", "en"]] = None

    model_config = ConfigDict(extra="forbid")


class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=64)
    email: EmailStr

    @field_validator("name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Name cannot be empty")
        return cleaned

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: EmailStr) -> str:
        return str(v).strip().lower()


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=128)

    @field_validator("password")
    @classmethod
    def reject_blank_password(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Password cannot be blank or whitespace only")
        return v


class UserUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=64)
    email: Optional[EmailStr] = None
    role: Optional[str] = Field(default=None, max_length=64)
    phone: Optional[str] = Field(default=None, max_length=32)
    department: Optional[str] = Field(default=None, max_length=128)
    institution: Optional[str] = Field(default=None, max_length=128)
    bio: Optional[str] = Field(default=None, max_length=1000)
    preferences: Optional[UserPreferencesUpdate] = None

    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("name")
    @classmethod
    def strip_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Name cannot be empty")
        return cleaned

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: Optional[EmailStr]) -> Optional[str]:
        if v is None:
            return None
        return str(v).strip().lower()

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v == "":
            return None
        cleaned = v.strip()
        if cleaned.lower() in FORBIDDEN_ROLE_TITLES or _FORBIDDEN_ROLE_PATTERN.search(cleaned):
            raise ValueError("This role title is reserved and cannot be assigned via profile update")
        return cleaned

    @model_validator(mode="after")
    def reject_null_required_fields(self) -> "UserUpdate":
        for field_name in ("name", "email", "preferences"):
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")
        return self


class UserRead(UserBase):
    id: int
    is_admin: bool = False
    role: Optional[str] = DEFAULT_USER_ROLE
    phone: Optional[str] = None
    department: Optional[str] = None
    institution: Optional[str] = None
    bio: Optional[str] = None
    preferences: Dict[str, Any] = Field(default_factory=dict)

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., min_length=10, max_length=4096)

    model_config = ConfigDict(str_strip_whitespace=True)


class LogoutRequest(BaseModel):
    refresh_token: Optional[str] = Field(default=None, max_length=4096)

    model_config = ConfigDict(str_strip_whitespace=True)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=6, max_length=128)

    @field_validator("new_password")
    @classmethod
    def reject_blank_new_password(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("New password cannot be blank or whitespace only")
        return v
