import uuid

from sqlmodel import Field

from app.models.base import Base


class Enrollment(Base, table=True):
    __tablename__ = "enrollments"
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    student_id: str = Field(foreign_key="profiles.student_id")
    course_code: str = Field(foreign_key="courses.code")
    status: str = Field(default="enrolled")
    enrolled_semester: str | None = Field(default=None, nullable=True)
