from pydantic import BaseModel, EmailStr

from app.core.constants import UserRole


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    email: EmailStr
    student_id: str | None = None
    role: UserRole
    chat_history_consent: bool
