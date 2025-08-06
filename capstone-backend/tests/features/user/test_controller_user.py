import uuid
import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock
from app.features.user.controller import UserController
from app.features.user.models import CreateResponse, DeleteResponse
from app.domain.user import UserEntity
from app.features.auth.dependencies import get_current_user


# Override for the dependency get_current_user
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
    # Set the dependency override so that the endpoint can authenticate without 401
    app.dependency_overrides[get_current_user] = override_get_current_user
    controller = UserController(mediator=mock_mediator)
    app.include_router(controller.router, prefix="/user")
    return app


@pytest.fixture
def client(test_app):
    return TestClient(test_app)


def test_create_user_success(client, mock_mediator):
    test_user = {
        "username": "john",
        "email": "john@example.com",
        "password": "secure123",
    }

    mock_response = CreateResponse(
        user={
            "user_id": str(uuid.uuid4()),
            "username": "john",
            "email": "john@example.com",
            "password": "hashedpassword",
        },
        message="User created successfully.",
    )
    mock_mediator.send_async.return_value = mock_response

    response = client.post("/user/", json=test_user)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["message"] == "User created successfully."
    assert response.json()["user"]["username"] == "john"


def test_delete_user_success(client, mock_mediator):
    user_id = str(uuid.uuid4())
    mock_mediator.send_async.return_value = DeleteResponse(
        message="User deleted successfully."
    )

    response = client.delete(f"/user/{user_id}")

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["message"] == "User deleted successfully."
