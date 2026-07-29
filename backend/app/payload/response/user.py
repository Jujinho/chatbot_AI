import uuid

from pydantic import EmailStr
from sqlmodel import SQLModel

from app.core.constants import UserRole


class UserPublic(SQLModel):
    id: uuid.UUID
    email: EmailStr
    name: str | None = None
    student_id: str | None = None
    role: UserRole
    is_active: bool | None = None
    chat_history_consent: bool
