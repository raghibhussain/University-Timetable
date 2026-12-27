
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CourseCreate(BaseModel):
    code: str = Field(min_length=2, max_length=30)
    title: str = Field(min_length=2, max_length=200)
    description: str | None = None

    credit_hours: Decimal = Field(gt=0, max_digits=3, decimal_places=1)
    theory_credit_hours: Decimal = Field(ge=0, max_digits=3, decimal_places=1)
    practical_credit_hours: Decimal = Field(ge=0, max_digits=3, decimal_places=1)

    course_type: str = Field(min_length=2, max_length=30)
    is_active: bool = True

    @model_validator(mode="after")
    def validate_credit_breakdown(self):
        if self.credit_hours != (
            self.theory_credit_hours + self.practical_credit_hours
        ):
            raise ValueError(
                "Total credit hours must equal theory plus practical credit hours."
            )
        return self


class CourseUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=2, max_length=30)
    title: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = None

    credit_hours: Decimal | None = Field(
        default=None, gt=0, max_digits=3, decimal_places=1
    )
    theory_credit_hours: Decimal | None = Field(
        default=None, ge=0, max_digits=3, decimal_places=1
    )
    practical_credit_hours: Decimal | None = Field(
        default=None, ge=0, max_digits=3, decimal_places=1
    )

    course_type: str | None = Field(default=None, min_length=2, max_length=30)
    is_active: bool | None = None

    @model_validator(mode="after")
    def validate_credit_breakdown(self):
        fields = (
            self.credit_hours,
            self.theory_credit_hours,
            self.practical_credit_hours,
        )

        if any(value is not None for value in fields):
            if any(value is None for value in fields):
                raise ValueError(
                    "When updating credit hours, provide total, theory, and practical credits together."
                )

            if self.credit_hours != (
                self.theory_credit_hours + self.practical_credit_hours
            ):
                raise ValueError(
                    "Total credit hours must equal theory plus practical credit hours."
                )

        return self


class CourseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    title: str
    description: str | None

    credit_hours: Decimal
    theory_credit_hours: Decimal
    practical_credit_hours: Decimal

    course_type: str
    is_active: bool
