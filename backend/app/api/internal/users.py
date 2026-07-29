import uuid

from fastapi import APIRouter, Depends

from app.api.deps import (
    PageableDep,
    UserServiceDep,
    get_current_admin,
)
from app.models.pagination import Page
from app.payload.request.user import UserCreate, UserUpdate
from app.payload.response.shared import Message
from app.payload.response.user import UserPublic

router = APIRouter()


@router.get(
    "/",
    dependencies=[Depends(get_current_admin)],
    response_model=Page[UserPublic],
)
def get_users(user_service: UserServiceDep, pageable: PageableDep) -> Page[UserPublic]:
    userPage: Page[UserPublic] = user_service.get_all_users(pageable)
    return userPage


@router.get(
    "/{user_id}",
    dependencies=[Depends(get_current_admin)],
    response_model=UserPublic,
)
def get_user(user_id: str, user_service: UserServiceDep) -> UserPublic:
    user: UserPublic = user_service.get_user_by_id(uuid.UUID(user_id))
    return user


@router.post(
    "/",
    dependencies=[Depends(get_current_admin)],
    response_model=UserPublic,
)
def create_user(user: UserCreate, user_service: UserServiceDep) -> UserPublic:
    new_user: UserPublic = user_service.create_user(user)
    return new_user


@router.put(
    "/{user_id}",
    dependencies=[Depends(get_current_admin)],
    response_model=UserPublic,
)
def update_user(
    user_id: str,
    user: UserUpdate,
    user_service: UserServiceDep,
) -> UserPublic:
    updated_user: UserPublic = user_service.update_user(uuid.UUID(user_id), user)
    return updated_user


@router.delete(
    "/{user_id}",
    dependencies=[Depends(get_current_admin)],
    response_model=Message,
)
def delete_user(user_id: str, user_service: UserServiceDep) -> Message:
    user_service.delete_user(uuid.UUID(user_id))
    return Message(message="User deleted successfully")
