
from sqlalchemy import (
    ForeignKey,
    UniqueConstraint,
    text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class CourseOffering(TimestampMixin, Base):
    __tablename__ = "course_offerings"

    __table_args__ = (
        UniqueConstraint(
        "academic_term_id",
        "cohort_id",
        "curriculum_course_id",
        name="uq_offering_term_cohort_curriculum"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    academic_term_id: Mapped[int] = mapped_column(
        ForeignKey("academic_terms.id"),
        nullable=False
    )

    cohort_id: Mapped[int] = mapped_column(
        ForeignKey("cohorts.id"),
        nullable=False
    )

    curriculum_course_id: Mapped[int] = mapped_column(
    ForeignKey("curriculum_courses.id"),
    nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        server_default=text("true"),
        nullable=False
    )

    academic_term: Mapped["AcademicTerm"] = relationship(
        back_populates="course_offerings"
    )

    cohort: Mapped["Cohort"] = relationship(
        back_populates="course_offerings"
    )

    curriculum_course: Mapped["CurriculumCourse"] = relationship(
        back_populates="course_offerings"
    )
    enrolments: Mapped[list["Enrolment"]] = relationship(
    back_populates="course_offering"
    )
    teaching_assignments: Mapped[list["TeachingAssignment"]] = relationship(
    back_populates="course_offering"
    )
    scheduled_sessions: Mapped[list["ScheduledSession"]] = relationship(
    back_populates="course_offering"
    )
