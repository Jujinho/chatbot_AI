import uuid
from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.user import User  # noqa: F401


class DocumentType(str, Enum):
    COURSE_CATALOG = "course_catalog"
    KNOWLEDGE_BASE = "knowledge_base"
    STUDENT_UPLOAD = "student_upload"


class DocumentStatus(str, Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    FAILED = "failed"
    INGESTED = "ingested"


class Document(Base, table=True):
    __tablename__ = "documents"
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    document_type: DocumentType = Field(default=DocumentType.STUDENT_UPLOAD)
    filename: str = Field(max_length=255, unique=True)
    blob_url: str | None = Field(default=None, max_length=255, unique=True)
    status: DocumentStatus = Field(default=DocumentStatus.PROCESSING)
    ingested_at: datetime | None = Field(default=None, nullable=True)
    owner_id: uuid.UUID | None = Field(
        foreign_key="users.id", default=None, nullable=True
    )
    owner: "User" = Relationship(back_populates="documents")
