import uuid
from typing import TYPE_CHECKING

from pydantic import EmailStr
from sqlmodel import Field, Relationship

from app.core.constants import UserRole
from app.models.base import Base

if TYPE_CHECKING:
    from app.models.chat import Conversation
    from app.models.document import Document


class User(Base, table=True):
    __tablename__ = "users"
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str | None = Field(default=None, max_length=255, nullable=True)
    email: EmailStr = Field(index=True, unique=True, max_length=255)
    hashed_password: str = Field(min_length=8, max_length=255)
    role: UserRole = Field(default=UserRole.STUDENT)
    chat_history_consent: bool = Field(default=False)
    is_active: bool = Field(default=True)

    conversations: list["Conversation"] = Relationship(back_populates="user")
    documents: list["Document"] = Relationship(back_populates="owner")
