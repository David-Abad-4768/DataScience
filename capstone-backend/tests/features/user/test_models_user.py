import uuid
import pytest
from pydantic import ValidationError
from app.features.user.models import (
    Token,
    TokenData,
    User,
    CreateModel,
    CreateResponse,
    DeleteModel,
    DeleteResponse,
)


def test_valid_create_model():
    data = CreateModel(
        username="testuser", email="test@example.com", password="secure123"
    )
    assert data.username == "testuser"
    assert data.email == "test@example.com"
    assert data.password == "secure123"


def test_create_model_invalid_email():
    with pytest.raises(ValidationError):
        CreateModel(username="testuser", email="not-an-email", password="123")


def test_user_model_full():
    user_id = uuid.uuid4()
    user = User(
        user_id=user_id,
        username="admin",
        email="admin@example.com",
        password="hashed",
    )
    assert user.user_id == user_id
    assert user.email == "admin@example.com"


def test_create_response_model():
    user = User(
        user_id=uuid.uuid4(),
        username="john",
        email="john@example.com",
        password="hashed",
    )
    response = CreateResponse(user=user, message="User created successfully.")
    assert response.message == "User created successfully."
    assert isinstance(response.user, User)


def test_delete_model_valid():
    user_id = uuid.uuid4()
    delete_model = DeleteModel(user_id=user_id)
    assert delete_model.user_id == user_id


def test_token_and_token_data():
    token = Token(access_token="abc123", token_type="bearer")
    data = TokenData(username="someone")

    assert token.token_type == "bearer"
    assert data.username == "someone"
