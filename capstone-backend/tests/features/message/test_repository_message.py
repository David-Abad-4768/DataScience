import uuid
import pytest
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.domain.message import MessageEntity
from app.core.base import Base
from app.features.message.repository import MessageRepository
from app.domain.message_type import MessageTypeEnum

# In-memory SQLite database
engine = create_engine("sqlite:///:memory:")
TestingSessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)


@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    yield db
    db.close()


def create_test_messages(db, chat_id: str, count: int = 5):
    now = datetime.utcnow()
    messages = [
        MessageEntity(
            message_id=str(uuid.uuid4()),
            chat_id=chat_id,
            content=f"Message {i}",
            type=MessageTypeEnum.CLIENT if i % 2 == 0 else MessageTypeEnum.SYSTEM,
            created_at=now - timedelta(minutes=i),
        )
        for i in range(count)
    ]
    db.add_all(messages)
    db.commit()
    return messages


def test_get_messages_by_chat_paged(db_session):
    repo = MessageRepository(db_session)
    chat_id = str(uuid.uuid4())

    # Create 5 messages for the chat
    create_test_messages(db_session, chat_id)

    # Get the most recent 3 messages
    result = repo.get_messages_by_chat_paged(chat_id=chat_id, limit=3, offset=0)

    assert len(result) == 3
    assert result[0].created_at > result[1].created_at
    assert result[1].created_at > result[2].created_at

    # Get next 2 messages
    result2 = repo.get_messages_by_chat_paged(chat_id=chat_id, limit=2, offset=3)
    assert len(result2) == 2
