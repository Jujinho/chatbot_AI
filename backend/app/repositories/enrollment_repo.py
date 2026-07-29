import uuid

from sqlmodel import Session, select

from app.models.enrollment import Enrollment
from app.repositories.base_repo import BaseRepository


class EnrollmentRepo(BaseRepository[Enrollment, uuid.UUID]):
    def __init__(self, session: Session):
        super().__init__(session, Enrollment, uuid.UUID)

    def find_by_student_id(self, student_id: str) -> list[Enrollment]:
        return self.session.exec(
            select(Enrollment).where(Enrollment.student_id == student_id)
        ).all()
