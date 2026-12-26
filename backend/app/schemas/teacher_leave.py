
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


LeaveType = Literal["Medical", "Personal", "Official", "Other"]
LeaveStatus = Literal["Pending", "Approved", "Rejected"]


class TeacherLeaveCreate(BaseModel):
    teacher_id: int = Field(gt=0)
    start_date: date
    end_date: date
    leave_type: LeaveType
    reason: str | None = None
    status: LeaveStatus = "Pending"

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date cannot be before start_date")
        return self


class TeacherLeaveUpdate(BaseModel):
    teacher_id: int | None = Field(default=None, gt=0)
    start_date: date | None = None
    end_date: date | None = None
    leave_type: LeaveType | None = None
    reason: str | None = None
    status: LeaveStatus | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if (
            self.start_date is not None
            and self.end_date is not None
            and self.end_date < self.start_date
        ):
            raise ValueError("end_date cannot be before start_date")

        return self


class TeacherLeaveResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    teacher_id: int
    start_date: date
    end_date: date
    leave_type: str
    reason: str | None
    status: str
