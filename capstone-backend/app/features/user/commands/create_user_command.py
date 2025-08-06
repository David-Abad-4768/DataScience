from mediatr import Mediator
from app.features.auth.auth_service import AuthService
from app.crosscutting.logger import get_logger
from app.domain.user import UserEntity
from app.features.user.models import CreateModel, CreateResponse, User
from app.features.user.repository import UserRepository

logger = get_logger(__name__)


class CreateCommand:
    def __init__(self, user: CreateModel):
        self.user = user


@Mediator.handler
class CreateCommandHandler:
    def __init__(self):
        self.user_repository = UserRepository.instance()
        self.auth_service = AuthService()

    async def handle(self, request: CreateCommand) -> CreateResponse:
        logger.info("Creating user: %s", request.user.username)
        user = UserEntity(
            username=request.user.username,
            email=request.user.email,
            password=AuthService.hash_password(request.user.password),
        )

        try:
            self.user_repository.create(user)
            return CreateResponse(
                user=User.model_validate(user, from_attributes=True),
                message="User created successfully.",
            )
        except ValueError as e:
            raise ValueError(f"Error creating user: {e}")
