"""Authentication routes (login, registration, email check)."""

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from core.constants import ERR_INVALID_CREDENTIALS, TOKEN_TYPE_BEARER
from core.exceptions import UnauthorizedError
from dependencies.services import get_auth_service, get_user_service
from schemas.user import Token, UserCreate, UserRead
from services.interfaces import AuthServiceInterface, UserServiceInterface

router = APIRouter()


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    auth_service: AuthServiceInterface = Depends(get_auth_service),
):
    user = auth_service.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise UnauthorizedError(ERR_INVALID_CREDENTIALS)
    access_token = auth_service.login_for_access_token(user)
    return {"access_token": access_token, "token_type": TOKEN_TYPE_BEARER}


@router.post("/create", response_model=UserRead)
def create_user(
    user: UserCreate,
    user_service: UserServiceInterface = Depends(get_user_service),
):
    return user_service.create_user(user)


@router.get("/check-email/{email}")
def check_email_exists(
    email: str,
    user_service: UserServiceInterface = Depends(get_user_service),
):
    user = user_service.get_user_by_email(email)
    return {"exists": user is not None}
