from datetime import UTC, datetime

from sqlmodel import Field, SQLModel


class Base(SQLModel):
    created_at: datetime = datetime.now(UTC)
    updated_at: datetime | None = Field(
        default=None, sa_column_kwargs={"onupdate": datetime.now(UTC)}
    )
    created_by: str | None = Field(default=None, sa_column_kwargs={"onupdate": None})
    updated_by: str | None = Field(default=None, sa_column_kwargs={"onupdate": None})
