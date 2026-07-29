import uuid

from app.errors.exceptions import BadRequestError, ConflictError, NotFoundError
from app.models import User
from app.models.pagination import Page, Pageable
from app.payload.request.user import UserCreate, UserUpdate
from app.payload.response.user import UserPublic
from app.repositories.user_repo import UserRepo
from app.security import password


class UserService:
    def __init__(self, user_repo: UserRepo):
        self.user_repo = user_repo

    def _to_public(self, user: User | None) -> UserPublic:
        if not user:
            raise NotFoundError(message="User not found")
        return UserPublic.model_validate(user)

    def _to_public_page(self, page: Page[User]) -> Page[UserPublic]:
        content: list[UserPublic] = [self._to_public(user) for user in page.content]
        return Page(
            content=content,
            total_pages=page.total_pages,
            total_elements=page.total_elements,
            page_number=page.page_number,
            page_size=page.page_size,
            is_last=page.is_last,
        )

    def get_all_users(self, pageable: Pageable) -> Page[UserPublic]:
        userPage: Page[User] = self.user_repo.find_all(pageable)
        return self._to_public_page(userPage)

    def get_all_active_users(self, pageable: Pageable) -> Page[UserPublic]:
        userPage: Page[User] = self.user_repo.find_all_active_users(pageable)
        return self._to_public_page(userPage)

    def get_user_by_id(self, user_id: uuid.UUID) -> UserPublic:
        user: User | None = self.user_repo.find_by_id(user_id)
        if not user:
            raise NotFoundError(message="User not found")
        return self._to_public(user)

    def get_user_by_email(self, email: str) -> UserPublic:
        user: User | None = self.user_repo.find_by_email(email)
        if not user:
            raise NotFoundError(message="User not found")
        return self._to_public(user)

    def create_user(self, user: UserCreate) -> UserPublic:
        if self.user_repo.find_by_email(user.email):
            raise ConflictError(message="User with this email already exists")

        user_db: User = User.model_validate(
            user, update={"hashed_password": password.get_password_hash(user.password)}
        )
        user_db.created_by = (
            user.created_by if user.created_by is not None else str(user_db.id)
        )
        saved_user = self.user_repo.save(user_db)
        return self._to_public(saved_user)

    def update_password(self, user_id: uuid.UUID, password_str: str) -> None:
        user_db: User | None = self.user_repo.find_by_id(user_id)
        if not user_db:
            raise NotFoundError(message="User not found")
        if password.verify_password(password_str, user_db.hashed_password):
            raise BadRequestError(
                message="New password is the same as the old password"
            )

        update_data = {
            "hashed_password": password.get_password_hash(password_str),
            "updated_by": str(user_db.id),
        }
        updated_user = user_db.sqlmodel_update(update_data)
        self.user_repo.save(updated_user)

    def update_user(self, user_id: uuid.UUID, user: UserUpdate) -> UserPublic:
        user_db: User | None = self.user_repo.find_by_id(user_id)
        if not user_db:
            raise NotFoundError(message="User not found")
        update_data = user.model_dump(exclude_unset=True, exclude_none=True)
        update_data["updated_by"] = (
            update_data["updated_by"]
            if "updated_by" in update_data
            else str(user_db.id)
        )
        if "password" in update_data:
            update_data["hashed_password"] = password.get_password_hash(
                update_data["password"]
            )
            del update_data["password"]
        updated_user = user_db.sqlmodel_update(update_data)
        self.user_repo.save(updated_user)
        return self._to_public(updated_user)

    def delete_user(self, user_id: uuid.UUID) -> None:
        user_db: User | None = self.user_repo.find_by_id(user_id)
        if not user_db:
            raise NotFoundError(message="User not found")
        self.user_repo.delete(user_db)
