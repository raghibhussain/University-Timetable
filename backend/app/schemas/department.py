from pydantic import BaseModel, ConfigDict, Field


class DepartmentCreate(BaseModel):
    faculty_id: int = Field(gt=0)
    name: str = Field(min_length=2, max_length=150)
    code: str = Field(min_length=2, max_length=30)


class DepartmentUpdate(BaseModel):
    faculty_id: int | None = Field(default=None, gt=0)
    name: str | None = Field(default=None, min_length=2, max_length=150)
    code: str | None = Field(default=None, min_length=2, max_length=30)
    is_active: bool | None = None


class DepartmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    faculty_id: int
    name: str
    code: str
    is_active: bool