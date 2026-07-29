import uuid
from typing import TYPE_CHECKING

from pydantic import EmailStr
from sqlmodel import Field

from app.models.base import Base

if TYPE_CHECKING:
    pass


class Profile(Base, table=True):
    __tablename__ = "profiles"
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    email: EmailStr = Field(unique=True, index=True)
    student_id: str = Field(unique=True)
    name: str
    program: str
    bio: str | None = Field(default=None)
    psychometric_result: str | None = Field(default=None)
