import uuid

from sqlmodel import Session

from app.models.document import Document
from app.repositories.base_repo import BaseRepository


class DocumentRepo(BaseRepository[Document, uuid.UUID]):
    def __init__(self, session: Session):
        super().__init__(session, Document, uuid.UUID)
