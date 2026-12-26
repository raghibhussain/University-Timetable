from pydantic import BaseModel, ConfigDict, Field


class ProgrammeCreate(BaseModel):
    department_id: int = Field(gt=0)
    name: str = Field(min_length=2, max_length=150)
    code: str = Field(min_length=2, max_length=30)
    degree_level: str = Field(min_length=2, max_length=50)
    duration_semesters: int = Field(gt=0, le=16)


class ProgrammeUpdate(BaseModel):
    department_id: int | None = Field(default=None, gt=0)
    name: str | None = Field(default=None, min_length=2, max_length=150)
    code: str | None = Field(default=None, min_length=2, max_length=30)
    degree_level: str | None = Field(default=None, min_length=2, max_length=50)
    duration_semesters: int | None = Field(default=None, gt=0, le=16)
    is_active: bool | None = None


class ProgrammeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    department_id: int
    name: str
    code: str
    degree_level: str
    duration_semesters: int
    is_active: bool