import uuid

from sqlmodel import SQLModel


class ChatRequest(SQLModel):
    content: str
    thread_id: uuid.UUID | None = None
