import uuid
from datetime import datetime
from typing import Literal

from sqlmodel import SQLModel


class ChatMessagePublic(SQLModel):
    id: str
    thread_id: uuid.UUID
    content: str
    role: Literal["user", "assistant"]
    created_at: datetime


class ChatResponse(SQLModel):
    messages: list[ChatMessagePublic]
    thread_id: uuid.UUID
    created_at: datetime
