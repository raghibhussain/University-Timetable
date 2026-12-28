from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=1, max_length=128)


class SetPasswordRequest(BaseModel):
    token: str = Field(min_length=10, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)


class PasswordSetupInfo(BaseModel):
    email: str
    role: str


class PasswordSetupResult(BaseModel):
    detail: str


class TeacherProfile(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: str
    full_name: str
    email: str
    designation: str | None = None
    specialization: str | None = None
    department_id: int | None = None


class StudentProfile(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_number: str
    full_name: str
    email: str | None = None
    cohort_id: int


class AuthUser(BaseModel):
    id: int
    email: str
    role: str
    is_active: bool
    last_login: datetime | None = None
    teacher_id: int | None = None
    student_id: int | None = None
    full_name: str | None = None
    teacher: TeacherProfile | None = None
    student: StudentProfile | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: AuthUser
