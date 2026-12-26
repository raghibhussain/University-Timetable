
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


TeachingRole = Literal["Lead", "Co-Teacher"]


class TeachingAssignmentCreate(BaseModel):
    teacher_id: int = Field(gt=0)
    course_offering_id: int = Field(gt=0)
    role: TeachingRole = "Lead"
    is_active: bool = True


class TeachingAssignmentUpdate(BaseModel):
    teacher_id: int | None = Field(default=None, gt=0)
    course_offering_id: int | None = Field(default=None, gt=0)
    role: TeachingRole | None = None
    is_active: bool | None = None


class TeachingAssignmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    teacher_id: int
    course_offering_id: int
    role: TeachingRole
    is_active: bool
