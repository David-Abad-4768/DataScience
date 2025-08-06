import uuid
import pytest
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.domain.chat import ChatEntity
from app.core.base import Base
from app.features.chat.repository import ChatRepository

# In-memory SQLite setup
engine = create_engine("sqlite:///:memory:")
TestingSessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)


@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    yield db
    db.close()


def create_chats_for_user(db, user_id: str, count: int = 3):
    now = datetime.utcnow()
    chats = [
        ChatEntity(
            chat_id=str(uuid.uuid4()),
            user_id=user_id,
            title=f"Chat {i}",
            created_at=now - timedelta(minutes=i),
        )
        for i in range(count)
    ]
    db.add_all(chats)
    db.commit()
    return chats


def test_get_by_chat_id(db_session):
    repo = ChatRepository(db_session)
    chat = ChatEntity(
        chat_id=str(uuid.uuid4()),
        user_id=str(uuid.uuid4()),
        title="Test Chat",
        created_at=datetime.utcnow(),
    )
    db_session.add(chat)
    db_session.commit()

    found = repo.get_by_chat_id(chat.chat_id)
    assert found is not None
    assert found.chat_id == chat.chat_id
    assert found.title == "Test Chat"


def test_get_chats_by_user_ordered_desc(db_session):
    repo = ChatRepository(db_session)
    user_id = str(uuid.uuid4())
    chats = create_chats_for_user(db_session, user_id, count=3)

    result = repo.get_chats_by_user(user_id)
    assert len(result) == 3
    assert result[0].created_at > result[1].created_at > result[2].created_at
    assert all(chat.user_id == user_id for chat in result)
