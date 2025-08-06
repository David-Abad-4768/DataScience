import uuid
import pytest
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.base import Base
from app.domain.message import MessageEntity
from app.domain.message_type import MessageTypeEnum
from app.domain.chat import ChatEntity

# Setup in-memory SQLite DB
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
def chat(db_session):
    chat = ChatEntity(user_id=str(uuid.uuid4()))
    db_session.add(chat)
    db_session.commit()
    db_session.refresh(chat)
    return chat


def test_message_entity_fields(db_session, chat):
    message = MessageEntity(
        chat_id=chat.chat_id,
        content="Hello from the test!",
        type=MessageTypeEnum.CLIENT,
    )

    db_session.add(message)
    db_session.commit()
    db_session.refresh(message)

    # Ensure UUID is assigned and valid
    assert isinstance(message.message_id, str)
    uuid_obj = uuid.UUID(message.message_id)
    assert str(uuid_obj) == message.message_id

    # Content and type
    assert message.content == "Hello from the test!"
    assert message.type == MessageTypeEnum.CLIENT

    # Timestamp should be close to now
    assert isinstance(message.created_at, datetime)
    assert (datetime.utcnow() - message.created_at).total_seconds() < 5

    # Relationship
    assert message.chat_id == chat.chat_id
    assert message.chat is not None
