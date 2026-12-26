
from pydantic import BaseModel, ConfigDict, Field


class CohortTermWorkingDayCreate(BaseModel):
    cohort_id: int = Field(gt=0)
    academic_term_id: int = Field(gt=0)
    day_of_week: int = Field(ge=0, le=5)


class CohortTermWorkingDayUpdate(BaseModel):
    cohort_id: int | None = Field(default=None, gt=0)
    academic_term_id: int | None = Field(default=None, gt=0)
    day_of_week: int | None = Field(default=None, ge=0, le=5)


class CohortTermWorkingDayResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cohort_id: int
    academic_term_id: int
    day_of_week: int
