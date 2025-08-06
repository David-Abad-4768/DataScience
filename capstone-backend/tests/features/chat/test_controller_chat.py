import uuid
import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock
from app.features.chat.controller import ChatController
from app.features.chat.models import ChatResponse
from app.domain.user import UserEntity
from app.features.auth.dependencies import get_current_user


# Simulación del usuario autenticado
def override_get_current_user():
    return UserEntity(
        user_id=str(uuid.uuid4()),
        username="testuser",
        email="test@example.com",
        password="hashedpassword",
    )


@pytest.fixture
def mock_mediator():
    return AsyncMock()


@pytest.fixture
def test_app(mock_mediator):
    app = FastAPI()
    app.dependency_overrides[get_current_user] = override_get_current_user
    controller = ChatController(mediator=mock_mediator)
    app.include_router(controller.router, prefix="/chat")
    return app


@pytest.fixture
def client(test_app):
    return TestClient(test_app)


def test_create_chat_success(client, mock_mediator):
    payload = {"title": "New Chat"}

    mock_response = ChatResponse(
        chat_id=uuid.uuid4(),
        title="New Chat",
        user_id=uuid.uuid4(),
        created_at="2023-01-01T00:00:00Z",
    )
    mock_mediator.send_async.return_value = mock_response

    response = client.post("/chat/", json=payload)
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["title"] == "New Chat"


def test_get_chats_success(client, mock_mediator):
    mock_chat = ChatResponse(
        chat_id=uuid.uuid4(),
        title="Project Ideas",
        user_id=uuid.uuid4(),
        created_at="2023-01-01T00:00:00Z",
    )
    mock_mediator.send_async.return_value = [mock_chat]

    response = client.get("/chat/")
    assert response.status_code == status.HTTP_200_OK
    assert isinstance(response.json(), list)
    assert response.json()[0]["title"] == "Project Ideas"


def test_delete_chat_success(client, mock_mediator):
    chat_id = str(uuid.uuid4())
    mock_mediator.send_async.return_value = None

    response = client.delete(f"/chat/{chat_id}")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["message"] == "Chat deleted successfully."
