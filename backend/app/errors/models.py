from sqlmodel import SQLModel


class ErrorDetail(SQLModel):
    code: str
    message: str
    target: str | None = None
    trace_id: str | None = None


class ErrorResponse(SQLModel):
    error: ErrorDetail
