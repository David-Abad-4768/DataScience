import pytest
from uuid import uuid4
from unittest.mock import patch, MagicMock

from app.features.user.commands.delete_user_command import (
    DeleteCommand,
    DeleteCommandHandler,
)
from app.features.user.models import DeleteResponse
from app.domain.user import UserEntity

pytestmark = pytest.mark.asyncio


async def test_delete_user_success(monkeypatch):
    class DummyRepo:
        def delete(self, user_id):
            assert isinstance(user_id, uuid4().__class__)

    monkeypatch.setattr(
        "app.features.user.commands.delete_user_command.UserRepository",
        lambda db: DummyRepo(),
    )
    monkeypatch.setattr(
        "app.features.user.commands.delete_user_command.SessionLocal",
        lambda: MagicMock(),
    )

    handler = DeleteCommandHandler()
    cmd = DeleteCommand(user_id=uuid4())
    response = await handler.handle(cmd)
    assert isinstance(response, DeleteResponse)
    assert response.message == "User deleted successfully."


async def test_delete_user_not_found(monkeypatch):
    class DummyRepo:
        def delete(self, user_id):
            raise ValueError("UserEntity with id not found")

    monkeypatch.setattr(
        "app.features.user.commands.delete_user_command.UserRepository",
        lambda db: DummyRepo(),
    )
    monkeypatch.setattr(
        "app.features.user.commands.delete_user_command.SessionLocal",
        lambda: MagicMock(),
    )

    handler = DeleteCommandHandler()
    cmd = DeleteCommand(user_id=uuid4())

    with pytest.raises(ValueError, match="UserEntity with id not found"):
        await handler.handle(cmd)


async def test_delete_user_raises_other_error(monkeypatch):
    class DummyRepo:
        def delete(self, user_id):
            raise RuntimeError("Unexpected failure")

    monkeypatch.setattr(
        "app.features.user.commands.delete_user_command.UserRepository",
        lambda db: DummyRepo(),
    )
    monkeypatch.setattr(
        "app.features.user.commands.delete_user_command.SessionLocal",
        lambda: MagicMock(),
    )

    handler = DeleteCommandHandler()
    cmd = DeleteCommand(user_id=uuid4())

    with pytest.raises(RuntimeError, match="Unexpected failure"):
        await handler.handle(cmd)


async def test_delete_user_repo_called(monkeypatch):
    called = {}

    class DummyRepo:
        def delete(self, user_id):
            called["deleted"] = user_id

    monkeypatch.setattr(
        "app.features.user.commands.delete_user_command.UserRepository",
        lambda db: DummyRepo(),
    )
    monkeypatch.setattr(
        "app.features.user.commands.delete_user_command.SessionLocal",
        lambda: MagicMock(),
    )

    handler = DeleteCommandHandler()
    user_id = uuid4()
    await handler.handle(DeleteCommand(user_id=user_id))

    assert called["deleted"] == user_id


async def test_db_closed(monkeypatch):
    class DummyRepo:
        def delete(self, user_id):
            pass

    closed = {"closed": False}

    class DummyDB:
        def close(self):
            closed["closed"] = True

    monkeypatch.setattr(
        "app.features.user.commands.delete_user_command.UserRepository",
        lambda db: DummyRepo(),
    )
    monkeypatch.setattr(
        "app.features.user.commands.delete_user_command.SessionLocal", lambda: DummyDB()
    )

    handler = DeleteCommandHandler()
    await handler.handle(DeleteCommand(user_id=uuid4()))

    assert closed["closed"] is True
