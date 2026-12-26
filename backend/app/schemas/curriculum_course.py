from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class CurriculumCourseCreate(BaseModel):
    programme_semester_id: int = Field(gt=0)
    course_id: int = Field(gt=0)
    course_category: Literal["Core", "Elective"]
    elective_group: str | None = Field(default=None, max_length=100)


class CurriculumCourseUpdate(BaseModel):
    programme_semester_id: int | None = Field(default=None, gt=0)
    course_id: int | None = Field(default=None, gt=0)
    course_category: Literal["Core", "Elective"] | None = None
    elective_group: str | None = Field(default=None, max_length=100)


class CurriculumCourseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    programme_semester_id: int
    course_id: int
    course_category: str
    elective_group: str | None