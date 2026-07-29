import uuid

from sqlmodel import Session, select

from app.models.profile import Profile
from app.repositories.base_repo import BaseRepository


class ProfileRepo(BaseRepository[Profile, uuid.UUID]):
    def __init__(self, session: Session):
        super().__init__(session, Profile, uuid.UUID)

    def find_by_student_id(self, student_id: str) -> Profile | None:
        return self.session.exec(
            select(Profile).where(Profile.student_id == student_id)
        ).first()

    def find_by_user_id(self, user_id: uuid.UUID) -> Profile | None:
        return self.session.exec(
            select(Profile).where(Profile.user_id == user_id)
        ).first()

    def find_by_email(self, email: str) -> Profile | None:
        return self.session.exec(select(Profile).where(Profile.email == email)).first()
