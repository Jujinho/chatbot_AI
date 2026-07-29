from sqlmodel import Session, select

from app.models.course import Course
from app.models.document import uuid
from app.repositories.base_repo import BaseRepository


class CourseRepo(BaseRepository[Course, uuid.UUID]):
    def __init__(self, session: Session):
        super().__init__(session, Course, uuid.UUID)

    def find_by_code(self, code: str) -> Course | None:
        return self.session.exec(select(Course).where(Course.code == code)).first()
