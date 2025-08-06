from app.domain.user import UserEntity
from app.core.database import SessionLocal
from app.core.base_repository import BaseRepository
from typing import Optional


class UserRepository(BaseRepository[UserEntity]):
    _instance = None

    def __init__(self, db):
        super().__init__(UserEntity, db)

    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls(SessionLocal())
        return cls._instance

    def get_by_username(self, username: str) -> Optional[UserEntity]:
        return self.db.query(self.model).filter(self.model.username == username).first()
