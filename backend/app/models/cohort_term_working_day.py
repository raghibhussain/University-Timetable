
from sqlalchemy import (
    ForeignKey,
    Integer,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class CohortTermWorkingDay(TimestampMixin, Base):
    __tablename__ = "cohort_term_working_days"

    __table_args__ = (
        UniqueConstraint(
            "cohort_id",
            "academic_term_id",
            "day_of_week",
            name="uq_cohort_term_working_day"
        ),
        CheckConstraint(
            "day_of_week BETWEEN 0 AND 5",
            name="ck_cohort_term_working_day"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    cohort_id: Mapped[int] = mapped_column(
        ForeignKey("cohorts.id"),
        nullable=False
    )

    academic_term_id: Mapped[int] = mapped_column(
        ForeignKey("academic_terms.id"),
        nullable=False
    )

    day_of_week: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    cohort: Mapped["Cohort"] = relationship(
        back_populates="term_working_days"
    )

    academic_term: Mapped["AcademicTerm"] = relationship(
        back_populates="cohort_working_days"
    )
