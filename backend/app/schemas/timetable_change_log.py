from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TimetableChangeLogCreate(BaseModel):
    timetable_id: int = Field(gt=0)
    change_type: str = Field(min_length=1, max_length=50)
    description: str = Field(min_length=1)
    old_values: dict | None = None
    new_values: dict | None = None
    changed_by: str | None = Field(default=None, max_length=150)


class TimetableChangeLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    timetable_id: int
    change_type: str
    description: str
    old_values: dict | None
    new_values: dict | None
    changed_by: str | None
    created_at: datetime
    updated_at: datetime