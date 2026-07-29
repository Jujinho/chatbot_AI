import uuid
from typing import Annotated

from fastapi import APIRouter, Form

from app.api.deps import CurrentUserDep, UserServiceDep
from app.errors.exceptions import UnauthorizedError
from app.payload.request.user import UserUpdate
from app.payload.response.shared import Message
from app.payload.response.user import UserPublic

router = APIRouter()


@router.get("/me", response_model=UserPublic)
def get_me(current_user: CurrentUserDep, user_service: UserServiceDep) -> UserPublic:
    user: UserPublic = user_service.get_user_by_id(current_user.id)
    return user


@router.get("/{user_id}", response_model=UserPublic)
def get_user(user_id: str, user_service: UserServiceDep) -> UserPublic:
    user: UserPublic = user_service.get_user_by_id(uuid.UUID(user_id))
    return user


@router.put("/{user_id}", response_model=UserPublic)
def update_user(
    user_id: uuid.UUID,
    request: Annotated[UserUpdate, Form()],
    user_service: UserServiceDep,
    current_user: CurrentUserDep,
) -> UserPublic:
    if user_id != current_user.id:
        raise UnauthorizedError(f"User {user_id} is not the current user")
    updated_user: UserPublic = user_service.update_user(user_id, request)
    return updated_user


@router.patch("/{user_id}/password", response_model=Message)
def update_password(
    user_id: uuid.UUID,
    request: Annotated[str, Form()],
    user_service: UserServiceDep,
    current_user: CurrentUserDep,
) -> Message:
    if user_id != current_user.id:
        raise UnauthorizedError(f"User {user_id} is not the current user")
    user_service.update_password(user_id, request)
    return Message(message="Password updated successfully")


@router.delete("/{user_id}", response_model=Message)
def delete_user(user_id: str, user_service: UserServiceDep) -> Message:
    user_service.delete_user(uuid.UUID(user_id))
    return Message(message="User deleted successfully")
