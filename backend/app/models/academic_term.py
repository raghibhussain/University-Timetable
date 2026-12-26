
from datetime import date

from sqlalchemy import (
    String,
    Date,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column,relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class AcademicTerm(TimestampMixin, Base):
    __tablename__ = "academic_terms"

    __table_args__ = (
        UniqueConstraint(
            "academic_year",
            "term_type",
            name="uq_academic_term_year_type"
        ),
        CheckConstraint(
            "term_type IN ('Fall', 'Spring', 'Summer')",
            name="ck_academic_term_type"
        ),
        CheckConstraint(
            "end_date > start_date",
            name="ck_academic_term_dates"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    code: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        nullable=False
    )

    academic_year: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    term_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        server_default="true",
        nullable=False
    )
    course_offerings: Mapped[list["CourseOffering"]] = relationship(
    back_populates="academic_term"
    )
    timetables: Mapped[list["Timetable"]] = relationship(
    back_populates="academic_term"
    )
    student_registrations: Mapped[list["StudentTermRegistration"]] = relationship(
    back_populates="academic_term"
    ) 
    cohort_working_days: Mapped[list["CohortTermWorkingDay"]] = relationship(
    back_populates="academic_term"
    )
