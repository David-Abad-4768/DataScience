from pydantic import BaseModel, EmailStr
from typing import Optional
from uuid import UUID


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class User(BaseModel):
    user_id: Optional[UUID] = None
    username: str
    email: EmailStr
    password: str

    class Config:
        from_attributes = True


class CreateModel(BaseModel):
    username: str
    email: EmailStr
    password: str

    class Config:
        from_attributes = True


class CreateResponse(BaseModel):
    user: User
    message: str

    class Config:
        from_attributes = True


class DeleteModel(BaseModel):
    user_id: UUID

    class Config:
        from_attributes = True


class DeleteResponse(BaseModel):
    message: str

    class Config:
        from_attributes = True
