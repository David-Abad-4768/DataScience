import logging
from uuid import UUID
from fastapi import APIRouter, HTTPException, status, Depends
from mediatr import Mediator

from app.features.user.models import CreateModel, CreateResponse, DeleteResponse
from app.features.user.commands.create_user_command import CreateCommand
from app.features.user.commands.delete_user_command import DeleteCommand
from app.features.auth.dependencies import get_current_user
from app.domain.user import UserEntity

logger = logging.getLogger(__name__)


class UserController:
    def __init__(self, mediator: Mediator):
        self.mediator = mediator
        self.router = APIRouter(tags=["User"])
        self.router.post("/", response_model=CreateResponse)(self.create_user)
        self.router.delete("/{user_id}", response_model=DeleteResponse)(
            self.delete_user
        )

    async def create_user(self, user: CreateModel) -> CreateResponse:
        logger.info("HTTP POST /user username=%s", user.username)
        try:
            return await self.mediator.send_async(CreateCommand(user))
        except ValueError as exc:
            logger.exception("CreateUser error")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
            )

    async def delete_user(
        self,
        user_id: UUID,
        current_user: UserEntity = Depends(get_current_user),
    ) -> DeleteResponse:
        logger.info("HTTP DELETE /user id=%s", user_id)
        try:
            return await self.mediator.send_async(DeleteCommand(user_id))
        except ValueError as exc:
            logger.exception("DeleteUser error id=%s", user_id)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
            )
