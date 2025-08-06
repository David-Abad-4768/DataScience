import pytest
from datetime import timedelta
from jose import jwt
from app.features.auth.auth_service import AuthService
from app.domain.user import UserEntity
from app.core.config import settings


class DummyRepo:
    def __init__(self):
        pass

    def get_by_username(self, u):
        return None


@pytest.fixture
def svc():
    return AuthService()


def test_authenticate_user_valid(svc):
    pwd = svc.hash_password("pw")
    user = UserEntity(user_id="1", username="u", email="e", password=pwd)
    svc.user_repo.get_by_username = lambda u: user
    assert svc.authenticate_user("u", "pw") is user


def test_authenticate_user_invalid(svc):
    pwd = svc.hash_password("pw")
    user = UserEntity(user_id="1", username="u", email="e", password=pwd)
    svc.user_repo.get_by_username = lambda u: user
    assert svc.authenticate_user("u", "bad") is None


def test_create_access_token(svc):
    tok = svc.create_access_token({"sub": "me"}, expires_delta=timedelta(minutes=1))
    dec = jwt.decode(tok, settings.secret_key, algorithms=[settings.algorithm])
    assert dec["sub"] == "me"


def test_hash_and_verify(svc):
    pwd = "abc"
    h = svc.hash_password(pwd)
    assert svc._verify(pwd, h)


def test_decode_token_valid(svc):
    tok = svc.create_access_token({"sub": "you"}, expires_delta=timedelta(minutes=1))
    assert svc.decode_token(tok)["sub"] == "you"


def test_decode_token_expired(svc):
    tok = svc.create_access_token({"sub": "you"}, expires_delta=timedelta(seconds=-1))
    with pytest.raises(Exception):
        svc.decode_token(tok)


def test_decode_token_invalid(svc):
    with pytest.raises(Exception):
        svc.decode_token("x.y.z")
