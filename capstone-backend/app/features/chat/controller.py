from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from uuid import UUID
from mediatr import Mediator

from app.features.chat.models import ChatCreateModel, ChatResponse
from app.features.chat.commands.create_chat_command import CreateChatCommand
from app.features.chat.commands.delete_chat_command import DeleteChatCommand
from app.features.chat.queries.get_chats_by_user_query import GetChatsByUserQuery
from app.features.auth.dependencies import get_current_user
from app.domain.user import UserEntity
from app.crosscutting.logger import get_logger

logger = get_logger(__name__)


class ChatController:
    def __init__(self, mediator: Mediator):
        self.mediator = mediator
        self.router = APIRouter(tags=["Chat"])
        self._add_routes()

    def _add_routes(self):
        self.router.post("/", response_model=ChatResponse)(self.create_chat)
        self.router.delete("/{chat_id}", response_model=dict)(self.delete_chat)
        self.router.get("/", response_model=List[ChatResponse])(
            self.get_chats_for_current_user
        )

    async def create_chat(
        self,
        chat: ChatCreateModel,
        current_user: UserEntity = Depends(get_current_user),
    ) -> ChatResponse:
        try:
            return await self.mediator.send_async(
                CreateChatCommand(chat, current_user.user_id)
            )
        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    async def delete_chat(self, chat_id: UUID) -> dict:
        try:
            await self.mediator.send_async(DeleteChatCommand(chat_id=chat_id))
            return {"message": "Chat deleted successfully."}
        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    async def get_chats_for_current_user(
        self, current_user: UserEntity = Depends(get_current_user)
    ) -> List[ChatResponse]:
        try:
            query = GetChatsByUserQuery(user_id=current_user.user_id)
            return await self.mediator.send_async(query)
        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
