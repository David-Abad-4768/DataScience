from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from app.domain.message_type import MessageTypeEnum


class MessageRequest(BaseModel):
    chat_id: UUID
    content: str


class MessageResponse(BaseModel):
    message_id: UUID
    chat_id: UUID
    content: str
    created_at: datetime
    type: MessageTypeEnum

    class Config:
        from_attributes = True


class AskQuestionResponse(BaseModel):
    client_message: MessageResponse
    system_message: MessageResponse
