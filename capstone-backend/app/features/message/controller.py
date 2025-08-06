# app/features/message/controller.py

import logging
from uuid import UUID
from typing import List

from fastapi import APIRouter, HTTPException, status, Depends, Query
from mediatr import Mediator
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.features.auth.dependencies import get_current_user
from app.features.message.commands.ask_question_command import AskQuestionCommand
from app.features.message.models import (
    MessageRequest,
    AskQuestionResponse,
    MessageResponse,
)
from app.features.message.queries.get_messages_by_chat_query import (
    GetMessagesByChatQuery,
)
from app.domain.user import UserEntity

logger = logging.getLogger(__name__)


class MessageController:
    def __init__(self, mediator: Mediator):
        self.mediator = mediator
        # **no** prefix here — we’ll mount with /message in main.py
        self.router = APIRouter(tags=["Message"])
        self._add_routes()

    def _add_routes(self) -> None:
        self.router.post(
            "/ask",
            response_model=AskQuestionResponse,
            description="Send a question and receive a response",
        )(self.ask_question)

        self.router.get(
            "/chat/{chat_id}",
            response_model=List[List[MessageResponse]],
            description="Get messages by chat in pairs, paginated",
        )(self.get_messages_by_chat)

    async def ask_question(
        self,
        request: MessageRequest,
        db: Session = Depends(get_db),
        current_user: UserEntity = Depends(get_current_user),
    ) -> AskQuestionResponse:
        logger.info(
            "POST /message/ask  user=%s  chat_id=%s",
            current_user.username,
            request.chat_id,
        )
        try:
            resp = await self.mediator.send_async(AskQuestionCommand(request, db))
            return resp
        except Exception as exc:
            logger.exception("AskQuestion error chat_id=%s", request.chat_id)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
            ) from exc

    async def get_messages_by_chat(
        self,
        chat_id: UUID,
        offset: int = Query(0, ge=0),
        page_size: int = Query(10, gt=0, le=100),
        db: Session = Depends(get_db),
        current_user: UserEntity = Depends(get_current_user),
    ) -> List[List[MessageResponse]]:
        logger.info(
            "GET /message/chat/%s  offset=%d  page_size=%d",
            chat_id,
            offset,
            page_size,
        )
        try:
            query = GetMessagesByChatQuery(
                chat_id=chat_id, page_size=page_size, offset=offset, db=db
            )
            return await self.mediator.send_async(query)
        except Exception as exc:
            logger.exception("GetMessagesByChat error chat_id=%s", chat_id)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
            ) from exc
