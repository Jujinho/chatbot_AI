import uuid

from sqlmodel import SQLModel

from app.models.document import DocumentStatus, DocumentType


class DocumentCreate(SQLModel):
    filename: str
    document_type: DocumentType
    status: DocumentStatus
    blob_url: str | None = None
    created_by: str | None = None
    owner_id: uuid.UUID | None = None
