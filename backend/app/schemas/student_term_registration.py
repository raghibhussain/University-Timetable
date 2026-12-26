
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


RegistrationStatus = Literal[
    "Registered",
    "On Leave",
    "Completed",
    "Withdrawn"
]


class StudentTermRegistrationCreate(BaseModel):
    student_id: int = Field(gt=0)
    academic_term_id: int = Field(gt=0)
    programme_semester_id: int = Field(gt=0)
    status: RegistrationStatus = "Registered"


class StudentTermRegistrationUpdate(BaseModel):
    student_id: int | None = Field(default=None, gt=0)
    academic_term_id: int | None = Field(default=None, gt=0)
    programme_semester_id: int | None = Field(default=None, gt=0)
    status: RegistrationStatus | None = None


class StudentTermRegistrationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    academic_term_id: int
    programme_semester_id: int
    status: RegistrationStatus
