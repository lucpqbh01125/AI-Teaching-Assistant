"""Authentication routes (login, refresh, logout, registration, password change, rate-limited)."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm

from core.config import settings
from core.constants import ERR_INVALID_CREDENTIALS
from core.exceptions import UnauthorizedError
from core.security import check_rate_limit
from dependencies.deps import get_current_user, oauth2_scheme
from dependencies.services import get_auth_service, get_user_service
from models.user import User
from schemas.user import (
    ChangePasswordRequest,
    LogoutRequest,
    RefreshTokenRequest,
    Token,
    UserCreate,
    UserRead,
)
from services.interfaces import AuthServiceInterface, UserServiceInterface

router = APIRouter()


def _enforce_rate_limit(request: Request, scope: str) -> None:
    if settings.ENVIRONMENT == "testing":
        return
    client_ip = request.client.host if request.client else "unknown"
    allowed = check_rate_limit(
        scope,
        client_ip,
        max_requests=settings.AUTH_RATE_LIMIT_MAX,
        window_seconds=settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
    )
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many authentication attempts. Please try again later.",
        )


@router.post("/login", response_model=Token)
def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    auth_service: AuthServiceInterface = Depends(get_auth_service),
):
    _enforce_rate_limit(request, "login")
    user = auth_service.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise UnauthorizedError(ERR_INVALID_CREDENTIALS)
    return auth_service.login_for_tokens(user)


@router.post("/refresh", response_model=Token)
def refresh_token(
    payload: RefreshTokenRequest,
    auth_service: AuthServiceInterface = Depends(get_auth_service),
):
    return auth_service.refresh_tokens(payload.refresh_token)


@router.post("/logout")
def logout(
    payload: LogoutRequest = LogoutRequest(),
    token: str = Depends(oauth2_scheme),
    auth_service: AuthServiceInterface = Depends(get_auth_service),
):
    auth_service.logout(token, refresh_token=payload.refresh_token)
    return {"message": "Logged out successfully"}


@router.put("/change-password")
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    auth_service: AuthServiceInterface = Depends(get_auth_service),
):
    auth_service.change_password(
        current_user, payload.current_password, payload.new_password
    )
    return {"message": "Password updated successfully"}


@router.post("/create", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(
    request: Request,
    user: UserCreate,
    user_service: UserServiceInterface = Depends(get_user_service),
):
    _enforce_rate_limit(request, "register")
    return user_service.create_user(user)


@router.get("/check-email/{email}")
def check_email_exists(
    request: Request,
    email: str,
    user_service: UserServiceInterface = Depends(get_user_service),
):
    _enforce_rate_limit(request, "check_email")
    user = user_service.get_user_by_email(email)
    return {"exists": user is not None}
