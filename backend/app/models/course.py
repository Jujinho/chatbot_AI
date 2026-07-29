import uuid

from sqlmodel import Field

from app.models.base import Base


class Course(Base, table=True):
    __tablename__ = "courses"
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    code: str = Field(default=None, unique=True)
    name: str = Field(default=None)
    description: str = Field(default=None)
    objectives: str = Field(default=None)
    credits: int = Field(default=None)
    semesters: str = Field(default=None)
