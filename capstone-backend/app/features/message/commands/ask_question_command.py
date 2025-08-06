import logging
from uuid import uuid4
from datetime import datetime

from mediatr import Mediator
from sqlalchemy.orm import Session

from app.domain.message import MessageEntity
from app.domain.message_type import MessageTypeEnum
from app.features.message.repository import MessageRepository
from app.embedding.embeddings import load_model
from app.querying.chroma_query import query_chromadb
from app.features.message.models import (
    MessageRequest,
    MessageResponse,
    AskQuestionResponse,
)

logger = logging.getLogger(__name__)


class AskQuestionCommand:
    def __init__(self, request: MessageRequest, db: Session):
        self.request = request
        self.db = db


@Mediator.handler
class AskQuestionCommandHandler:
    def __init__(self):
        self.model = load_model()

    async def handle(self, command: AskQuestionCommand) -> AskQuestionResponse:
        db: Session = command.db
        repo = MessageRepository(db)

        content = command.request.content
        chat_id = command.request.chat_id
        logger.info("AskQuestion start chat_id=%s content='%s'", chat_id, content)

        client_msg = MessageEntity(
            message_id=str(uuid4()),
            chat_id=chat_id,
            content=content,
            type=MessageTypeEnum.CLIENT,
            created_at=datetime.utcnow(),
        )
        repo.create(client_msg)
        logger.info("Client message stored id=%s", client_msg.message_id)

        system_content = query_chromadb(query=content, model=self.model)
        if not system_content:
            system_content = "No related content found."
        logger.info("Chroma result len=%d", len(system_content))

        system_msg = MessageEntity(
            message_id=str(uuid4()),
            chat_id=chat_id,
            content=system_content,
            type=MessageTypeEnum.SYSTEM,
            created_at=datetime.utcnow(),
        )
        repo.create(system_msg)
        logger.info("System message stored id=%s", system_msg.message_id)

        return AskQuestionResponse(
            client_message=MessageResponse.model_validate(client_msg),
            system_message=MessageResponse.model_validate(system_msg),
        )
