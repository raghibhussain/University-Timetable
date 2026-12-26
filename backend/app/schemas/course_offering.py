
from pydantic import BaseModel, ConfigDict, Field


class CourseOfferingCreate(BaseModel):
    academic_term_id: int = Field(gt=0)
    cohort_id: int = Field(gt=0)
    curriculum_course_id: int = Field(gt=0)
    is_active: bool = True


class CourseOfferingUpdate(BaseModel):
    academic_term_id: int = Field(default=None, gt=0)
    cohort_id: int = Field(default=None, gt=0)
    curriculum_course_id: int = Field(default=None, gt=0)
    is_active: bool | None = None


class CourseOfferingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    academic_term_id: int
    cohort_id: int
    curriculum_course_id: int
    is_active: bool
