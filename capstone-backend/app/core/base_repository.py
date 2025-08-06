from typing import Type, TypeVar, Generic, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.database import SessionLocal

T = TypeVar("T")


class BaseRepository(Generic[T]):
    def __init__(self, model: Type[T], db: Session):
        self.model = model
        self.db = db

    def get(self, id: int) -> T:
        instance = self.db.get(self.model, id)
        if instance is None:
            raise ValueError(f"{self.model.__name__} with id {id} not found.")
        return instance

    def get_all(self) -> List[T]:
        return self.db.query(self.model).all()

    def create(self, obj: T) -> T:
        try:
            self.db.add(obj)
            self.db.commit()
            self.db.refresh(obj)
            return obj
        except IntegrityError as e:
            self.db.rollback()
            self.refresh_db()
            raise ValueError(self._parse_integrity_error(e)) from e

    def update(self, obj: T) -> T:
        try:
            updated_obj = self.db.merge(obj)
            self.db.commit()
            return updated_obj
        except IntegrityError as e:
            self.db.rollback()
            self.refresh_db()
            raise ValueError(self._parse_integrity_error(e)) from e

    def delete(self, id: int) -> None:
        instance = self.get(id)
        self.db.delete(instance)
        self.db.commit()

    def refresh_db(self):
        self.db.close()
        self.db = SessionLocal()

    def _parse_integrity_error(self, error: IntegrityError) -> str:
        orig_msg = str(error.orig)
        err_msg = orig_msg.split(":")[-1].replace("\n", "").strip()

        parts = err_msg.split(".")
        if len(parts) >= 2:
            table, column = parts[-2], parts[-1]
            return f"Duplicate entry for {column} in {table}. Please choose a different value."
        else:
            return "An error occurred while processing your request."
