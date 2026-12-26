
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


EnrolmentType = Literal["Regular", "Repeat", "Extra"]
EnrolmentStatus = Literal["Enrolled", "Dropped", "Completed"]


class EnrolmentCreate(BaseModel):
    student_id: int = Field(gt=0)
    course_offering_id: int = Field(gt=0)
    enrolment_type: EnrolmentType
    status: EnrolmentStatus = "Enrolled"


class EnrolmentUpdate(BaseModel):
    student_id: int = Field(default=None, gt=0)
    course_offering_id: int = Field(default=None, gt=0)
    enrolment_type: EnrolmentType | None = None
    status: EnrolmentStatus | None = None


class EnrolmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    course_offering_id: int
    enrolment_type: EnrolmentType
    status: EnrolmentStatus
