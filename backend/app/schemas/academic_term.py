from datetime import date
from pydantic import BaseModel, ConfigDict, Field


class AcademicTermCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    code: str = Field(min_length=2, max_length=30)
    academic_year: str = Field(min_length=4, max_length=20)
    term_type: str = Field(pattern=r"^(Fall|Spring|Summer)$")
    start_date: date
    end_date: date
    is_active: bool = True


class AcademicTermUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    code: str | None = Field(default=None, min_length=2, max_length=30)
    academic_year: str | None = Field(default=None, min_length=4, max_length=20)
    term_type: str | None = Field(default=None, pattern=r"^(Fall|Spring|Summer)$")
    start_date: date | None = None
    end_date: date | None = None
    is_active: bool | None = None


class AcademicTermResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    academic_year: str
    term_type: str
    start_date: date
    end_date: date
    is_active: bool