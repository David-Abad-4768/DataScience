import logging
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import HTTPException, status
from jose import ExpiredSignatureError, JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings
from app.core.database import SessionLocal
from app.features.user.repository import UserRepository
from app.domain.user import UserEntity

logger = logging.getLogger(__name__)
_pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:

    def __init__(self) -> None:
        self.db = SessionLocal()
        self.user_repo = UserRepository(self.db)

    def authenticate_user(self, username: str, password: str) -> UserEntity | None:
        try:
            user = self.user_repo.get_by_username(username)
            if not user or not self._verify(password, user.password):
                return None
            return user
        finally:
            self.db.close()

    def create_access_token(
        self, data: dict[str, Any], expires_delta: timedelta | None = None
    ) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + (expires_delta or timedelta(hours=24))
        to_encode["exp"] = expire
        token = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
        logger.debug("JWT issued for %s exp=%s", data.get("sub"), expire.isoformat())
        return token

    @staticmethod
    def decode_token(token: str) -> dict[str, Any]:
        try:
            return jwt.decode(
                token, settings.secret_key, algorithms=[settings.algorithm]
            )
        except ExpiredSignatureError as exc:
            raise HTTPException(status_code=400, detail="Token has expired") from exc
        except JWTError as exc:
            raise HTTPException(status_code=400, detail="Invalid token") from exc

    def _verify(self, plain: str, hashed: str) -> bool:
        return _pwd_ctx.verify(plain, hashed)

    @staticmethod
    def hash_password(password: str) -> str:
        return _pwd_ctx.hash(password)
