import logging
from datetime import timedelta
from fastapi import APIRouter, HTTPException, status
from app.features.auth.models import Token, LoginRequest
from app.features.auth.auth_service import AuthService
from app.crosscutting.logger import get_logger
from app.core.config import settings

logger = get_logger(__name__)


class AuthController:
    def __init__(self, auth_service: AuthService | None = None):
        self.auth_service = auth_service or AuthService()
        self.router = APIRouter(tags=["Auth"])
        self._add_routes()

    def _add_routes(self) -> None:
        self.router.post("/login", response_model=Token)(self.login)

    async def login(self, credentials: LoginRequest):
        logger.info("Logging in user: %s", credentials.username)
        user = self.auth_service.authenticate_user(
            credentials.username, credentials.password
        )
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
            )

        expires = timedelta(minutes=settings.access_token_expire_minutes)
        token = self.auth_service.create_access_token(
            data={"sub": user.username}, expires_delta=expires
        )
        return {"access_token": token, "token_type": "bearer"}
