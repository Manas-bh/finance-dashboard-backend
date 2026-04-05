from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from enum import Enum

class RoleEnum(str, Enum):
    viewer = "viewer"
    analyst = "analyst"
    admin = "admin"

class UserBase(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    role: RoleEnum

    class Config:
        from_attributes = True

class UserCreate(UserBase):
    password: str = Field(min_length=6)

class UserResponse(UserBase):
    id: str
    is_active: bool
    created_at: datetime