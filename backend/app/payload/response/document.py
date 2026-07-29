import uuid

from sqlmodel import SQLModel

from app.models.document import DocumentStatus, DocumentType


class DocumentPublic(SQLModel):
    id: uuid.UUID
    filename: str
    document_type: DocumentType
    status: DocumentStatus
    blob_url: str | None = None
    owner_id: uuid.UUID | None = None
