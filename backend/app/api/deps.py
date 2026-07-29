from collections.abc import Generator
from typing import Annotated

from fastapi import Cookie, Depends, Query
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session

from app.core.config import settings
from app.core.constants import UserRole
from app.core.db import engine
from app.errors.exceptions import ForbiddenError, UnauthorizedError
from app.models.pagination import FilterParams, Pageable
from app.payload.response.user import UserPublic
from app.repositories import (
    ConversationRepo,
    CourseRepo,
    DocumentRepo,
    EnrollmentRepo,
    ProfileRepo,
    UserRepo,
)
from app.services import AuthService, ChatService, DocumentService, UserService

FilterParamsDep = Annotated[FilterParams, Query()]


def get_pageable(filter_params: FilterParamsDep) -> Pageable:
    return Pageable.from_filter_params(filter_params)


PageableDep = Annotated[Pageable, Depends(get_pageable)]


def get_db() -> Generator[Session]:
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_db)]


### Repsitories Dependencies
def get_user_repo(session: SessionDep) -> UserRepo:
    return UserRepo(session)


def get_conversation_repo(session: SessionDep) -> ConversationRepo:
    return ConversationRepo(session)


def get_document_repo(session: SessionDep) -> DocumentRepo:
    return DocumentRepo(session)


def get_profile_repo(session: SessionDep) -> ProfileRepo:
    return ProfileRepo(session)


def get_enrollment_repo(session: SessionDep) -> EnrollmentRepo:
    return EnrollmentRepo(session)


def get_course_repo(session: SessionDep) -> CourseRepo:
    return CourseRepo(session)


UserRepoDep = Annotated[UserRepo, Depends(get_user_repo)]
ConversationRepoDep = Annotated[ConversationRepo, Depends(get_conversation_repo)]
DocumentRepoDep = Annotated[DocumentRepo, Depends(get_document_repo)]
ProfileRepoDep = Annotated[ProfileRepo, Depends(get_profile_repo)]
EnrollmentRepoDep = Annotated[EnrollmentRepo, Depends(get_enrollment_repo)]
CourseRepoDep = Annotated[CourseRepo, Depends(get_course_repo)]


### Services Dependencies
def get_user_service(user_repo: UserRepoDep) -> UserService:
    return UserService(user_repo)


def get_auth_service(
    user_repo: UserRepoDep, profile_repo: ProfileRepoDep
) -> AuthService:
    return AuthService(user_repo, profile_repo)


def get_chat_service(conversation_repo: ConversationRepoDep) -> ChatService:
    return ChatService(conversation_repo)


def get_document_service(document_repo: DocumentRepoDep) -> DocumentService:
    return DocumentService(document_repo)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]
AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]
DocumentServiceDep = Annotated[DocumentService, Depends(get_document_service)]

### Auth Dependencies
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.BACKEND_API_STR}/auth/token")
TokenHeaderDep = Annotated[str, Depends(oauth2_scheme)]
TokenCookieDep = Annotated[str, Depends(Cookie(key=settings.COOKIE_NAME))]


# TODO: Fix this. Only one of the token is used.
def get_current_user(
    auth_service: AuthServiceDep,
    token_header: TokenHeaderDep,
    token_cookie: TokenCookieDep | None = Cookie(None, alias=settings.COOKIE_NAME),
) -> UserPublic:
    token = token_header or token_cookie
    if not token:
        raise UnauthorizedError(message="User is not authenticated")
    return auth_service.get_current_user(token)


CurrentUserDep = Annotated[UserPublic, Depends(get_current_user)]


def get_current_admin(
    current_user: CurrentUserDep, user_service: UserServiceDep
) -> UserPublic:
    if current_user.role != UserRole.ADMIN:
        raise ForbiddenError(message="User is not an admin")
    current_admin = user_service.get_user_by_id(current_user.id)
    if current_admin.role != UserRole.ADMIN:
        raise ForbiddenError(message="User is not an admin")
    if not current_admin.is_active:
        raise ForbiddenError(message="User is not active")
    return current_admin


def get_current_staff(
    current_user: CurrentUserDep, user_service: UserServiceDep
) -> UserPublic:
    current_staff = user_service.get_user_by_id(current_user.id)
    if current_staff.role != UserRole.STAFF:
        raise ForbiddenError(message="User is not a staff")
    if not current_staff.is_active:
        raise ForbiddenError(message="User is not active")
    if current_user.role != UserRole.STAFF:
        raise ForbiddenError(message="User is not a staff")
    return current_staff


AdminDep = Annotated[UserPublic, Depends(get_current_admin)]
StaffDep = Annotated[UserPublic, Depends(get_current_staff)]
