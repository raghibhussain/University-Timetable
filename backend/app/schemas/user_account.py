from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


UserRole = Literal["Admin", "Teacher", "Student"]


class UserAccountCreate(BaseModel):
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=8, max_length=128)
    role: UserRole
    teacher_id: int | None = Field(default=None, gt=0)
    student_id: int | None = Field(default=None, gt=0)


class UserAccountUpdate(BaseModel):
    email: str | None = Field(default=None, min_length=5, max_length=150)
    password: str | None = Field(
        default=None,
        min_length=8,
        max_length=128,
    )
    role: UserRole | None = None
    teacher_id: int | None = Field(default=None, gt=0)
    student_id: int | None = Field(default=None, gt=0)
    is_active: bool | None = None


class UserAccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: str
    teacher_id: int | None
    student_id: int | None
    is_active: bool
    last_login: datetime | None
    created_at: datetime
    updated_at: datetime