from pydantic import BaseModel, Field
from datetime import date, datetime
from enum import Enum

class RecordTypeEnum(str, Enum):
    income = "income"
    expense = "expense"

class RecordBase(BaseModel):
    amount: float = Field(gt=0)
    type: RecordTypeEnum
    category: str = Field(min_length=1)
    date: date
    notes: str | None = None

    class Config:
        from_attributes = True

class RecordCreate(RecordBase):
    pass

class RecordResponse(RecordBase):
    id: str
    user_id: str
    created_at: datetime