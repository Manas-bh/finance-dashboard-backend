from datetime import date as date_type, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, model_validator

class RecordTypeEnum(str, Enum):
    income = "income"
    expense = "expense"

class RecordBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    amount: float = Field(gt=0)
    type: RecordTypeEnum
    category: str = Field(min_length=1)
    date: date_type
    notes: str | None = None

class RecordCreate(RecordBase):
    model_config = ConfigDict(extra="forbid")

class RecordUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    amount: float | None = Field(default=None, gt=0)
    type: RecordTypeEnum | None = None
    category: str | None = Field(default=None, min_length=1)
    date: date_type | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def validate_non_nullable_updates(self):
        for field_name in ("amount", "type", "category", "date"):
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")
        return self

class RecordResponse(RecordBase):
    id: str
    user_id: str
    created_at: datetime
