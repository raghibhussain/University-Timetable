from pydantic import BaseModel, ConfigDict, Field


class CohortCreate(BaseModel):
    programme_id: int = Field(gt=0)
    code: str = Field(min_length=2, max_length=50)
    admission_year: int = Field(ge=2000)
    expected_graduation_year: int = Field(ge=2000)
    is_active: bool = True


class CohortUpdate(BaseModel):
    programme_id: int | None = Field(default=None, gt=0)
    code: str | None = Field(default=None, min_length=2, max_length=50)
    admission_year: int | None = Field(default=None, ge=2000)
    expected_graduation_year: int | None = Field(default=None, ge=2000)
    is_active: bool | None = None


class CohortResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    programme_id: int
    code: str
    admission_year: int
    expected_graduation_year: int
    is_active: bool