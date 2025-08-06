import uuid
from datetime import datetime
import pytest
from pydantic import ValidationError
from app.domain.message_type import MessageTypeEnum
from app.features.message.models import (
    MessageRequest,
    MessageResponse,
    AskQuestionResponse,
)


def test_message_request_valid():
    request = MessageRequest(chat_id=uuid.uuid4(), content="What's the best phone?")
    assert isinstance(request.chat_id, uuid.UUID)
    assert request.content == "What's the best phone?"


def test_message_request_missing_content():
    with pytest.raises(ValidationError):
        MessageRequest(chat_id=uuid.uuid4())


def test_message_response_valid():
    response = MessageResponse(
        message_id=uuid.uuid4(),
        chat_id=uuid.uuid4(),
        content="iPhone 15 Pro is excellent for photography.",
        created_at=datetime.utcnow(),
        type=MessageTypeEnum.SYSTEM,
    )

    assert isinstance(response.message_id, uuid.UUID)
    assert isinstance(response.created_at, datetime)
    assert response.type == MessageTypeEnum.SYSTEM


def test_ask_question_response_structure():
    message_data = {
        "message_id": uuid.uuid4(),
        "chat_id": uuid.uuid4(),
        "content": "What are the best Xiaomi phones?",
        "created_at": datetime.utcnow(),
        "type": MessageTypeEnum.CLIENT,
    }

    response = AskQuestionResponse(
        client_message=MessageResponse(**message_data),
        system_message=MessageResponse(**message_data),
    )

    assert isinstance(response.client_message, MessageResponse)
    assert response.client_message.content == "What are the best Xiaomi phones?"
