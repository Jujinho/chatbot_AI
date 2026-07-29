import uuid

from sqlmodel import Session, select

from app.models.chat import Conversation, ConversationStatus
from app.repositories.base_repo import BaseRepository


class ConversationRepo(BaseRepository[Conversation, uuid.UUID]):
    def __init__(self, session: Session):
        super().__init__(session, Conversation, uuid.UUID)

    def find_active_by_user_id(self, user_id: uuid.UUID) -> list[Conversation]:
        query = select(Conversation).where(
            Conversation.user_id == user_id,
            Conversation.status == ConversationStatus.ACTIVE,
        )
        return self.session.exec(query).all()
