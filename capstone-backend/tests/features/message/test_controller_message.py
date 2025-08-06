import uuid
import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock
from app.features.message.controller import MessageController
from app.features.message.models import (
    MessageRequest,
    AskQuestionResponse,
    MessageResponse,
)
from app.domain.user import UserEntity
from app.features.auth.dependencies import get_current_user


# Override function for the authentication dependency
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
    # Override the authentication dependency for all endpoints
    app.dependency_overrides[get_current_user] = override_get_current_user
    controller = MessageController(mediator=mock_mediator)
    app.include_router(controller.router, prefix="/message")
    return app


@pytest.fixture
def client(test_app):
    return TestClient(test_app)


def test_ask_question_success(client, mock_mediator):
    # Prepare the request payload for the /ask endpoint
    payload = {
        "chat_id": str(uuid.uuid4()),
        "content": "What is the best smartphone for photography?",
    }

    # Create dummy response for AskQuestionResponse
    dummy_client_message = MessageResponse(
        message_id=uuid.uuid4(),
        chat_id=uuid.uuid4(),
        content=payload["content"],
        created_at="2023-01-01T00:00:00Z",
        type="client",
    )
    dummy_system_message = MessageResponse(
        message_id=uuid.uuid4(),
        chat_id=uuid.uuid4(),
        content="The Samsung Galaxy S23 Ultra is excellent for photography.",
        created_at="2023-01-01T00:00:00Z",
        type="system",
    )
    dummy_response = AskQuestionResponse(
        client_message=dummy_client_message, system_message=dummy_system_message
    )
    mock_mediator.send_async.return_value = dummy_response

    # Call the /ask endpoint
    response = client.post("/message/ask", json=payload)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    # Check that the client_message content matches the payload and the system_message content is as expected
    assert data["client_message"]["content"] == payload["content"]
    assert data["system_message"]["content"] == dummy_system_message.content


def test_get_messages_by_chat_success(client, mock_mediator):
    # Prepare a dummy chat id for the query
    chat_id = str(uuid.uuid4())

    # Create dummy list of message pairs (each pair is a list of MessageResponse dicts)
    dummy_pair = [
        {
            "message_id": str(uuid.uuid4()),
            "chat_id": chat_id,
            "content": "Client message sample",
            "created_at": "2023-01-01T00:00:00Z",
            "type": "client",
        },
        {
            "message_id": str(uuid.uuid4()),
            "chat_id": chat_id,
            "content": "System response sample",
            "created_at": "2023-01-01T00:00:01Z",
            "type": "system",
        },
    ]
    dummy_response = [dummy_pair]  # a list of message pairs
    mock_mediator.send_async.return_value = dummy_response

    # Define query parameters (offset y page_size)
    params = {"offset": 0, "page_size": 10}
    response = client.get(f"/message/chat/{chat_id}", params=params)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    # Verify that the response is a list of pairs
    assert isinstance(data, list)
    for pair in data:
        assert isinstance(pair, list)
        # Aquí asumimos que cada par contiene al menos un mensaje (idealmente 2)
        assert len(pair) >= 1
