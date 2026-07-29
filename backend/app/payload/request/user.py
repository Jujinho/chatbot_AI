from pydantic import EmailStr
from sqlmodel import Field, SQLModel

from app.core.constants import UserRole


class UserCreate(SQLModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=255)
    name: str | None = Field(default=None, max_length=255, nullable=True)
    role: UserRole = Field(default=UserRole.STUDENT)
    chat_history_consent: bool | None = Field(default=False)
    created_by: str | None = Field(default=None)


class UserUpdate(SQLModel):
    chat_history_consent: bool | None = Field(default=False)
    password: str | None = Field(min_length=8, max_length=255, default=None)
    updated_by: str | None = Field(default=None)
