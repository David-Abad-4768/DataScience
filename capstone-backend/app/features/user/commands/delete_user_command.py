import logging
from uuid import UUID
from mediatr import Mediator
from app.core.database import SessionLocal
from app.features.user.models import DeleteResponse
from app.features.user.repository import UserRepository

logger = logging.getLogger(__name__)


class DeleteCommand:
    def __init__(self, user_id: UUID):
        self.user_id = user_id


@Mediator.handler
class DeleteCommandHandler:
    def __init__(self):
        self.db = SessionLocal()
        self.user_repo = UserRepository(self.db)

    async def handle(self, cmd: DeleteCommand) -> DeleteResponse:
        logger.info("Deleting user id=%s", cmd.user_id)
        try:
            self.user_repo.delete(cmd.user_id)
            return DeleteResponse(message="User deleted successfully.")
        finally:
            self.db.close()
