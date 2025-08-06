import logging
from datetime import datetime
from mediatr import Mediator
from app.core.database import SessionLocal
from app.domain.chat import ChatEntity
from app.features.chat.models import ChatCreateModel, ChatResponse
from app.features.chat.repository import ChatRepository

logger = logging.getLogger(__name__)


class CreateChatCommand:
    def __init__(self, chat: ChatCreateModel, user_id: str):
        self.chat = chat
        self.user_id = user_id


@Mediator.handler
class CreateChatCommandHandler:
    def __init__(self):
        self.db = SessionLocal()
        self.chat_repo = ChatRepository(self.db)

    async def handle(self, cmd: CreateChatCommand) -> ChatResponse:
        logger.info("CreateChat user_id=%s title=%s", cmd.user_id, cmd.chat.title)
        try:
            chat = ChatEntity(
                title=cmd.chat.title,
                user_id=cmd.user_id,
                created_at=datetime.utcnow(),
            )
            self.chat_repo.create(chat)
            return ChatResponse.from_orm(chat)
        finally:
            self.db.close()
