from typing import List
from uuid import UUID
from mediatr import Mediator
from pydantic import BaseModel
from app.core.database import SessionLocal
from app.features.chat.repository import ChatRepository
from app.features.chat.models import ChatResponse


class GetChatsByUserQuery(BaseModel):
    user_id: UUID


@Mediator.handler
class GetChatsByUserQueryHandler:
    def __init__(self):
        self.db = SessionLocal()
        self.chat_repo = ChatRepository(self.db)

    async def handle(self, q: GetChatsByUserQuery) -> List[ChatResponse]:
        try:
            chats = self.chat_repo.get_chats_by_user(str(q.user_id))
            return [ChatResponse.from_orm(c) for c in chats]
        finally:
            self.db.close()
