
from datetime import time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


AvailabilityType = Literal["Available", "Unavailable"]


class TeacherAvailabilityCreate(BaseModel):
    teacher_id: int = Field(gt=0)
    day_of_week: int = Field(ge=0, le=5)
    start_time: time
    end_time: time
    availability_type: AvailabilityType
    is_active: bool = True

    @model_validator(mode="after")
    def validate_times(self):
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be later than start_time")

        if self.start_time < time(8, 30) or self.end_time > time(17, 30):
            raise ValueError("Time must be between 08:30 and 17:30")

        return self


class TeacherAvailabilityUpdate(BaseModel):
    teacher_id: int | None = Field(default=None, gt=0)
    day_of_week: int | None = Field(default=None, ge=0, le=5)
    start_time: time | None = None
    end_time: time | None = None
    availability_type: AvailabilityType | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def validate_times(self):
        if self.start_time is not None and self.end_time is not None:
            if self.end_time <= self.start_time:
                raise ValueError("end_time must be later than start_time")

        if self.start_time is not None and self.start_time < time(8, 30):
            raise ValueError("start_time cannot be before 08:30")

        if self.end_time is not None and self.end_time > time(17, 30):
            raise ValueError("end_time cannot be after 17:30")

        return self


class TeacherAvailabilityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    teacher_id: int
    day_of_week: int
    start_time: time
    end_time: time
    availability_type: str
    is_active: bool
