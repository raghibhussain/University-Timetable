from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CourseCreate(BaseModel):
    code: str = Field(min_length=2, max_length=30)
    title: str = Field(min_length=2, max_length=200)
    description: str | None = None
    credit_hours: Decimal = Field(gt=0, max_digits=3, decimal_places=1)
    course_type: str = Field(min_length=2, max_length=30)
    is_active: bool = True


class CourseUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=2, max_length=30)
    title: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = None
    credit_hours: Decimal | None = Field(
        default=None, gt=0, max_digits=3, decimal_places=1
    )
    course_type: str | None = Field(default=None, min_length=2, max_length=30)
    is_active: bool | None = None


class CourseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    title: str
    description: str | None
    credit_hours: Decimal
    course_type: str
    is_active: bool