import uuid
from enum import Enum
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from app.models.user import User

from .base import Base

if TYPE_CHECKING:
    from app.models.user import User  # noqa: F401


class ConversationStatus(str, Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"


class ChatMessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"


class Conversation(Base, table=True):
    __tablename__ = "conversations"
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    title: str = Field(default="New Chat", max_length=100)
    status: ConversationStatus = Field(default=ConversationStatus.ACTIVE)

    user_id: uuid.UUID = Field(foreign_key="users.id", index=True)
    user: User = Relationship(back_populates="conversations")


class ConversationCreate(SQLModel):
    title: str = Field(default="New Chat", max_length=100)
