
from sqlalchemy import (
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    CheckConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class Cohort(TimestampMixin, Base):
    __tablename__ = "cohorts"

    __table_args__ = (
        UniqueConstraint(
            "programme_id",
            "admission_year",
            name="uq_cohort_programme_admission_year"
        ),
        CheckConstraint(
            "admission_year >= 2000",
            name="ck_cohort_admission_year"
        ),
        CheckConstraint(
            "expected_graduation_year >= admission_year",
            name="ck_cohort_graduation_year"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    programme_id: Mapped[int] = mapped_column(
        ForeignKey("programmes.id"),
        nullable=False
    )

    code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    admission_year: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    expected_graduation_year: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        server_default=text("true"),
        nullable=False
    )

    programme: Mapped["Programme"] = relationship(
        back_populates="cohorts"
    )
    students: Mapped[list["Student"]] = relationship(
        back_populates="cohort"
    )
    course_offerings: Mapped[list["CourseOffering"]] = relationship(
    back_populates="cohort"
    )
    term_working_days: Mapped[list["CohortTermWorkingDay"]] = relationship(
    back_populates="cohort"
    )
