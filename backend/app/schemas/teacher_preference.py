
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


PreferredPeriod = Literal["Morning", "Afternoon", "Evening", "Any"]


class TeacherPreferenceCreate(BaseModel):
    teacher_id: int = Field(gt=0)
    preferred_period: PreferredPeriod = "Any"
    max_daily_hours: int | None = Field(default=None, gt=0, le=24)
    avoid_consecutive_classes: bool = False
    prefer_consecutive_classes: bool = False
    notes: str | None = Field(default=None, max_length=500)


class TeacherPreferenceUpdate(BaseModel):
    teacher_id: int | None = Field(default=None, gt=0)
    preferred_period: PreferredPeriod | None = None
    max_daily_hours: int | None = Field(default=None, gt=0, le=24)
    avoid_consecutive_classes: bool | None = None
    prefer_consecutive_classes: bool | None = None
    notes: str | None = Field(default=None, max_length=500)


class TeacherPreferenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    teacher_id: int
    preferred_period: str
    max_daily_hours: int | None
    avoid_consecutive_classes: bool
    prefer_consecutive_classes: bool
    notes: str | None
