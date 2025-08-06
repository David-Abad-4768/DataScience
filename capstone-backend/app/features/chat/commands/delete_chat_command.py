import logging
from uuid import UUID
from mediatr import Mediator
from app.core.database import SessionLocal
from app.features.chat.repository import ChatRepository

logger = logging.getLogger(__name__)


class DeleteChatCommand:
    def __init__(self, chat_id: UUID):
        self.chat_id = chat_id


@Mediator.handler
class DeleteChatCommandHandler:
    def __init__(self):
        self.db = SessionLocal()
        self.chat_repo = ChatRepository(self.db)

    async def handle(self, cmd: DeleteChatCommand) -> dict:
        logger.info("DeleteChat chat_id=%s", cmd.chat_id)
        try:
            self.chat_repo.delete(cmd.chat_id)
            return {"message": "Chat deleted successfully."}
        finally:
            self.db.close()
