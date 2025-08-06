import pytest
from uuid import uuid4
from unittest.mock import patch
from app.features.user.commands.create_user_command import (
    CreateCommand,
    CreateCommandHandler,
)
from app.features.user.models import CreateModel, CreateResponse, User
from app.domain.user import UserEntity

pytestmark = pytest.mark.asyncio


def fake_hashed(pw: str) -> str:
    return f"hashed-{pw}"


class DummyUserRepo:
    def __init__(self):
        self.created = []

    def create(self, user: UserEntity):
        self.created.append(user)
        return user


class FailingUserRepo:
    def create(self, user: UserEntity):
        raise ValueError("DB error")


async def test_create_user_success(monkeypatch):
    user_data = CreateModel(
        username="john", email="john@example.com", password="secret"
    )
    repo = DummyUserRepo()

    monkeypatch.setattr(
        "app.features.user.commands.create_user_command.UserRepository.instance",
        lambda: repo,
    )
    monkeypatch.setattr(
        "app.features.user.commands.create_user_command.AuthService.hash_password",
        fake_hashed,
    )

    handler = CreateCommandHandler()
    result: CreateResponse = await handler.handle(CreateCommand(user_data))

    assert result.message == "User created successfully."
    assert result.user.username == user_data.username
    assert result.user.email == user_data.email
    assert repo.created[0].password == "hashed-secret"


async def test_create_user_failure(monkeypatch):
    user_data = CreateModel(
        username="fail", email="fail@example.com", password="secret"
    )

    monkeypatch.setattr(
        "app.features.user.commands.create_user_command.UserRepository.instance",
        lambda: FailingUserRepo(),
    )
    monkeypatch.setattr(
        "app.features.user.commands.create_user_command.AuthService.hash_password",
        fake_hashed,
    )

    handler = CreateCommandHandler()
    with pytest.raises(ValueError, match="Error creating user: DB error"):
        await handler.handle(CreateCommand(user_data))


async def test_password_is_hashed(monkeypatch):
    user_data = CreateModel(username="hash", email="hash@example.com", password="12345")
    repo = DummyUserRepo()

    monkeypatch.setattr(
        "app.features.user.commands.create_user_command.UserRepository.instance",
        lambda: repo,
    )
    monkeypatch.setattr(
        "app.features.user.commands.create_user_command.AuthService.hash_password",
        fake_hashed,
    )

    handler = CreateCommandHandler()
    await handler.handle(CreateCommand(user_data))

    assert repo.created[0].password == "hashed-12345"


async def test_created_user_has_required_fields(monkeypatch):
    user_data = CreateModel(
        username="tester", email="tester@example.com", password="pw"
    )
    repo = DummyUserRepo()

    monkeypatch.setattr(
        "app.features.user.commands.create_user_command.UserRepository.instance",
        lambda: repo,
    )
    monkeypatch.setattr(
        "app.features.user.commands.create_user_command.AuthService.hash_password",
        fake_hashed,
    )

    handler = CreateCommandHandler()
    result = await handler.handle(CreateCommand(user_data))

    assert isinstance(result.user, User)
    assert result.user.username == "tester"
    assert result.user.email == "tester@example.com"


async def test_user_repository_called_once(monkeypatch):
    user_data = CreateModel(
        username="called", email="called@example.com", password="pw"
    )
    repo = DummyUserRepo()

    monkeypatch.setattr(
        "app.features.user.commands.create_user_command.UserRepository.instance",
        lambda: repo,
    )
    monkeypatch.setattr(
        "app.features.user.commands.create_user_command.AuthService.hash_password",
        fake_hashed,
    )

    handler = CreateCommandHandler()
    await handler.handle(CreateCommand(user_data))

    assert len(repo.created) == 1
