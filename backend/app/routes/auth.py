"""Authentication routes (login, refresh, logout, registration, password change, rate-limited)."""

from fastapi import APIRouter, Body, Depends, Path, Request, status
from fastapi.security import OAuth2PasswordRequestForm

from core.constants import ERR_INVALID_CREDENTIALS
from core.exceptions import UnauthorizedError
from dependencies.deps import get_current_user, oauth2_scheme
from dependencies.rate_limit import enforce_auth_rate_limit, rate_limit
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


@router.post("/login", response_model=Token, dependencies=[Depends(rate_limit("login"))])
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    auth_service: AuthServiceInterface = Depends(get_auth_service),
):
    user = auth_service.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise UnauthorizedError(ERR_INVALID_CREDENTIALS)
    return auth_service.login_for_tokens(user)


@router.post("/refresh", response_model=Token, dependencies=[Depends(rate_limit("refresh"))])
def refresh_token(
    payload: RefreshTokenRequest,
    auth_service: AuthServiceInterface = Depends(get_auth_service),
):
    return auth_service.refresh_tokens(payload.refresh_token)


@router.post("/logout")
def logout(
    payload: LogoutRequest = Body(default_factory=LogoutRequest),
    token: str = Depends(oauth2_scheme),
    auth_service: AuthServiceInterface = Depends(get_auth_service),
):
    auth_service.logout(token, refresh_token=payload.refresh_token)
    return {"message": "Logged out successfully"}


@router.put("/change-password")
def change_password(
    request: Request,
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    auth_service: AuthServiceInterface = Depends(get_auth_service),
):
    enforce_auth_rate_limit(request, f"change_password:{current_user.id}")
    auth_service.change_password(
        current_user, payload.current_password, payload.new_password
    )
    return {"message": "Password updated successfully"}


@router.post(
    "/create",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit("register"))],
)
def create_user(
    user: UserCreate,
    user_service: UserServiceInterface = Depends(get_user_service),
):
    return user_service.create_user(user)


@router.get("/check-email/{email}", dependencies=[Depends(rate_limit("check_email"))])
def check_email_exists(
    email: str = Path(..., min_length=3, max_length=254),
    user_service: UserServiceInterface = Depends(get_user_service),
):
    user = user_service.get_user_by_email(email)
    return {"exists": user is not None}
