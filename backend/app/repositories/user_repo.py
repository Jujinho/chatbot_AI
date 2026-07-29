import uuid

from sqlmodel import Session, select

from app.models import User
from app.models.pagination import Page, Pageable

from .base_repo import BaseRepository

PILOT_EMAIL_LIST = ["user1@rmit.edu.vn", "user2@rmit.edu.vn", "user3@rmit.edu.vn"]


class UserRepo(BaseRepository[User, uuid.UUID]):
    def __init__(self, session: Session):
        super().__init__(session, User, uuid.UUID)

    def find_active_user_by_id(self, user_id: uuid.UUID) -> User | None:
        user = super().find_by_id(user_id)
        if not user or not user.is_active:
            return None
        return user

    def find_active_user_by_email(self, email: str) -> User | None:
        user = self.session.exec(select(User).where(User.email == email)).first()
        if not user or not user.is_active:
            return None
        return user

    def find_by_email(self, email: str) -> User | None:
        user = self.session.exec(select(User).where(User.email == email)).first()
        if not user:
            return None
        return user

    def find_all_active_users(self, pageable: Pageable | None = None) -> Page[User]:
        spec = select(User).where(User.is_active)
        return super().find_all(pageable, spec)
