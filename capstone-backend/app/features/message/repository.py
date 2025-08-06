import logging
from app.domain.message import MessageEntity
from app.core.base_repository import BaseRepository
from typing import List

logger = logging.getLogger(__name__)


class MessageRepository(BaseRepository[MessageEntity]):
    def __init__(self, db):
        super().__init__(MessageEntity, db)

    def get_messages_by_chat_paged(
        self, chat_id: str, limit: int, offset: int
    ) -> List[MessageEntity]:
        logger.info(
            "Fetching messages chat_id=%s limit=%d offset=%d", chat_id, limit, offset
        )
        return (
            self.db.query(self.model)
            .filter(self.model.chat_id == chat_id)
            .order_by(self.model.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
