
from pydantic import BaseModel, ConfigDict, Field


class TeacherCreate(BaseModel):
    department_id: int | None = None
    employee_id: str = Field(min_length=2, max_length=50)
    full_name: str = Field(min_length=2, max_length=150)
    email: str = Field(min_length=5, max_length=150)
    phone: str | None = Field(default=None, max_length=30)
    designation: str | None = Field(default=None, max_length=100)
    qualification: str | None = Field(default=None, max_length=200)
    specialization: str | None = None
    is_active: bool = True


class TeacherUpdate(BaseModel):
    department_id: int | None = None
    employee_id: str | None = Field(default=None, min_length=2, max_length=50)
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    email: str | None = Field(default=None, min_length=5, max_length=150)
    phone: str | None = Field(default=None, max_length=30)
    designation: str | None = Field(default=None, max_length=100)
    qualification: str | None = Field(default=None, max_length=200)
    specialization: str | None = None
    is_active: bool | None = None


class TeacherResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    department_id: int | None
    employee_id: str
    full_name: str
    email: str
    phone: str | None
    designation: str | None
    qualification: str | None
    specialization: str | None
    is_active: bool
