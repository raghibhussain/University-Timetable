
from datetime import time

from pydantic import BaseModel, ConfigDict, Field, model_validator


UNIVERSITY_START = time(8, 30)
UNIVERSITY_END = time(17, 30)


class TimeSlotCreate(BaseModel):
    day_of_week: int = Field(ge=0, le=5)
    label: str = Field(min_length=1, max_length=50)
    start_time: time
    end_time: time
    is_active: bool = True

    @model_validator(mode="after")
    def validate_time_range(self):
        if not (
            UNIVERSITY_START <= self.start_time
            and self.end_time <= UNIVERSITY_END
        ):
            raise ValueError(
                "Time must be between 08:30 and 17:30"
            )

        if self.end_time <= self.start_time:
            raise ValueError("End time must be after start time")

        return self


class TimeSlotUpdate(BaseModel):
    day_of_week: int | None = Field(default=None, ge=0, le=5)
    label: str | None = Field(default=None, min_length=1, max_length=50)
    start_time: time | None = None
    end_time: time | None = None
    is_active: bool | None = None


class TimeSlotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    day_of_week: int
    label: str
    start_time: time
    end_time: time
    is_active: bool
