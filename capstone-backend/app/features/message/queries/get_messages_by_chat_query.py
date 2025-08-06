from uuid import UUID
from typing import List

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from mediatr import Mediator

from app.features.message.repository import MessageRepository
from app.features.message.models import MessageResponse


class GetMessagesByChatQuery(BaseModel):
    chat_id: UUID
    page_size: int = Field(default=10, gt=0, le=100)
    offset: int = Field(default=0, ge=0)
    db: Session

    class Config:
        arbitrary_types_allowed = True


@Mediator.handler
class GetMessagesByChatQueryHandler:
    async def handle(
        self, query: GetMessagesByChatQuery
    ) -> List[List[MessageResponse]]:
        repo = MessageRepository(query.db)
        messages = repo.get_messages_by_chat_paged(
            chat_id=str(query.chat_id),
            limit=query.page_size * 2,
            offset=query.offset,
        )

        pairs: List[List[MessageResponse]] = []
        buffer: List[MessageResponse] = []

        for m in sorted(messages, key=lambda x: x.created_at, reverse=True):
            buffer.append(MessageResponse.model_validate(m))
            if len(buffer) == 2:
                pairs.append(buffer[::-1])
                buffer = []

        if buffer:
            pairs.append(buffer[::-1])

        return pairs
