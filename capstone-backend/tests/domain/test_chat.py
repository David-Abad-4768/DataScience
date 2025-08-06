import uuid
import pytest
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.base import Base
from app.domain.chat import ChatEntity
from app.domain.user import UserEntity

# Setup SQLite in-memory DB for testing
engine = create_engine("sqlite:///:memory:")
SessionLocal = sessionmaker(bind=engine)


@pytest.fixture(scope="module")
def db_session():
    Base.metadata.create_all(engine)
    db = SessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(engine)


@pytest.fixture
def user(db_session):
    user = UserEntity(
        username="chatuser", email="chatuser@example.com", password="securepass"
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def test_chat_entity_fields(db_session, user):
    chat = ChatEntity(
        title="Test Chat",
        user_id=user.user_id,
    )
    db_session.add(chat)
    db_session.commit()
    db_session.refresh(chat)

    # Validate chat_id is a valid UUID string
    assert isinstance(chat.chat_id, str)
    uuid_obj = uuid.UUID(chat.chat_id)
    assert str(uuid_obj) == chat.chat_id

    # Validate fields
    assert chat.title == "Test Chat"
    assert chat.user_id == user.user_id
    assert isinstance(chat.created_at, datetime)
    assert (datetime.utcnow() - chat.created_at).total_seconds() < 5

    # Validate relationship
    assert chat.user is not None
    assert chat.user.username == "chatuser"
