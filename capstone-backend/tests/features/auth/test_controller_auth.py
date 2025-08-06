import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from app.features.auth.controller import AuthController
from app.features.auth.models import Token
from app.domain.user import UserEntity


@pytest.fixture
def mock_auth_service():
    return MagicMock()


@pytest.fixture
def test_app(mock_auth_service):
    app = FastAPI()
    controller = AuthController(auth_service=mock_auth_service)
    app.include_router(controller.router, prefix="/auth")
    return app


@pytest.fixture
def client(test_app):
    return TestClient(test_app)


def test_login_success(client, mock_auth_service):
    # Arrange
    credentials = {"username": "testuser", "password": "secure123"}
    user = UserEntity(
        user_id="fake-id",
        username="testuser",
        email="test@example.com",
        password="hashed123",
    )
    mock_auth_service.authenticate_user.return_value = user
    mock_auth_service.create_access_token.return_value = "test-token"

    # Act
    response = client.post("/auth/login", json=credentials)

    # Assert
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"access_token": "test-token", "token_type": "bearer"}


def test_login_failure_invalid_credentials(client, mock_auth_service):
    # Arrange
    credentials = {"username": "wronguser", "password": "wrongpass"}
    mock_auth_service.authenticate_user.return_value = None

    # Act
    response = client.post("/auth/login", json=credentials)

    # Assert
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Incorrect username or password"
