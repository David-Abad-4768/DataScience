from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class ChatBase(BaseModel):
    title: Optional[str] = None


class ChatCreateModel(ChatBase):
    class Config:
        from_attributes = True


class ChatUpdateModel(BaseModel):
    title: str

    class Config:
        from_attributes = True


class ChatResponse(BaseModel):
    chat_id: UUID
    title: Optional[str] = None
    user_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
