
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


TimetableStatus = Literal["Draft", "Published", "Archived"]


class TimetableCreate(BaseModel):
    academic_term_id: int = Field(gt=0)
    name: str = Field(min_length=1, max_length=150)
    version_number: int = Field(ge=1)
    status: TimetableStatus = "Draft"
    generated_at: datetime | None = None


class TimetableUpdate(BaseModel):
    academic_term_id: int | None = Field(default=None, gt=0)
    name: str | None = Field(default=None, min_length=1, max_length=150)
    version_number: int | None = Field(default=None, ge=1)
    status: TimetableStatus | None = None
    generated_at: datetime | None = None


class TimetableResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    academic_term_id: int
    name: str
    version_number: int
    status: str
    generated_at: datetime | None
