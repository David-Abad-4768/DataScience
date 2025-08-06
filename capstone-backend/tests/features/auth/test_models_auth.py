import pytest
from pydantic import ValidationError
from app.features.auth.models import Token, TokenData, LoginRequest


def test_token_model_valid():
    token = Token(access_token="abc123", token_type="bearer")
    assert token.access_token == "abc123"
    assert token.token_type == "bearer"


def test_token_data_optional_username():
    data = TokenData()
    assert data.username is None

    data = TokenData(username="user1")
    assert data.username == "user1"


def test_login_request_valid():
    login = LoginRequest(username="testuser", password="testpass")
    assert login.username == "testuser"
    assert login.password == "testpass"


def test_login_request_missing_fields():
    with pytest.raises(ValidationError):
        LoginRequest(username="onlyusername")

    with pytest.raises(ValidationError):
        LoginRequest(password="onlypassword")
