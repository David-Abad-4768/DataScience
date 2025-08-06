import uuid
from datetime import datetime
import pytest
from pydantic import ValidationError
from app.features.chat.models import ChatCreateModel, ChatUpdateModel, ChatResponse


def test_chat_create_model_valid():
    model = ChatCreateModel(title="Project Chat")
    assert model.title == "Project Chat"


def test_chat_create_model_empty():
    model = ChatCreateModel()
    assert model.title is None


def test_chat_update_model_valid():
    model = ChatUpdateModel(title="Renamed Chat")
    assert model.title == "Renamed Chat"


def test_chat_update_model_missing_title():
    with pytest.raises(ValidationError):
        ChatUpdateModel()


def test_chat_response_valid():
    model = ChatResponse(
        chat_id=uuid.uuid4(),
        title="Chat Room",
        user_id=uuid.uuid4(),
        created_at=datetime.utcnow(),
    )
    assert isinstance(model.chat_id, uuid.UUID)
    assert isinstance(model.user_id, uuid.UUID)
    assert isinstance(model.created_at, datetime)
    assert model.title == "Chat Room"
