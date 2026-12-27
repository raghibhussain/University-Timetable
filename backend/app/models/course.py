
from sqlalchemy import (
    String,
    Integer,
    Numeric,
    Text,
    CheckConstraint,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class Course(TimestampMixin, Base):
    __tablename__ = "courses"

    __table_args__ = (
        UniqueConstraint(
            "code",
            name="uq_course_code"
        ),
        CheckConstraint(
            "credit_hours > 0",
            name="ck_course_credit_hours"
        ),
        CheckConstraint(
            "theory_credit_hours >= 0",
            name="ck_course_theory_credits"
        ),
        CheckConstraint(
            "practical_credit_hours >= 0",
            name="ck_course_practical_credits"
        ),
        CheckConstraint(
            "credit_hours = theory_credit_hours + practical_credit_hours",
            name="ck_course_credit_breakdown"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    code: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    credit_hours: Mapped[float] = mapped_column(
        Numeric(3, 1),
        nullable=False
    )
    theory_credit_hours: Mapped[float] = mapped_column(
        Numeric(3, 1),
        nullable=False
    )
    
    practical_credit_hours: Mapped[float] = mapped_column(
        Numeric(3, 1),
        nullable=False
    )

    course_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        server_default=text("true"),
        nullable=False
    )
    curriculum_courses: Mapped[list["CurriculumCourse"]] = relationship(
    back_populates="course"
    )
