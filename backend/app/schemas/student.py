from pydantic import BaseModel, ConfigDict, Field


class StudentCreate(BaseModel):
    cohort_id: int = Field(gt=0)
    student_number: str = Field(min_length=2, max_length=50)
    full_name: str = Field(min_length=2, max_length=150)
    email: str | None = Field(default=None, max_length=150)
    phone: str | None = Field(default=None, max_length=30)
    is_active: bool = True


class StudentUpdate(BaseModel):
    cohort_id: int | None = Field(default=None, gt=0)
    student_number: str | None = Field(default=None, min_length=2, max_length=50)
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    email: str | None = Field(default=None, max_length=150)
    phone: str | None = Field(default=None, max_length=30)
    is_active: bool | None = None


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cohort_id: int
    student_number: str
    full_name: str
    email: str | None
    phone: str | None
    is_active: bool