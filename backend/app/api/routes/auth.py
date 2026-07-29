from typing import Annotated

from fastapi import APIRouter, Depends, Form, Response
from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import AuthServiceDep
from app.payload.request.user import UserCreate
from app.payload.response.shared import Message
from app.payload.response.user import UserPublic
from app.security.schemas import Token

router = APIRouter()


@router.post("/register")
def register(
    user_create: Annotated[UserCreate, Form()], auth_service: AuthServiceDep
) -> UserPublic:
    """
    Register a new user
    """
    return auth_service.register(user_create)


@router.post("/login")
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    auth_service: AuthServiceDep,
    response: Response,
) -> Message:
    """
    Login a user
    """
    return auth_service.login(response, form_data.username, form_data.password)


@router.post("/token")
def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    auth_service: AuthServiceDep,
) -> Token:
    # authenticate user
    return auth_service.login_for_access_token(form_data.username, form_data.password)


@router.post("/logout")
async def logout(auth_service: AuthServiceDep, response: Response) -> Message:
    """
    Logout a user
    """
    return auth_service.logout(response)
