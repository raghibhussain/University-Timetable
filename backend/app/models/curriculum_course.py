
from sqlalchemy import (
    ForeignKey,
    String,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class CurriculumCourse(TimestampMixin, Base):
    __tablename__ = "curriculum_courses"

    __table_args__ = (
        UniqueConstraint(
            "programme_semester_id",
            "course_id",
            name="uq_curriculum_semester_course"
        ),
        CheckConstraint(
            "course_category IN ('Core', 'Elective')",
            name="ck_curriculum_course_category"
        ),
        CheckConstraint(
            "(course_category = 'Core' AND elective_group IS NULL) OR "
            "(course_category = 'Elective' AND elective_group IS NOT NULL)",
            name="ck_curriculum_elective_group"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    programme_semester_id: Mapped[int] = mapped_column(
        ForeignKey("programme_semesters.id"),
        nullable=False
    )

    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id"),
        nullable=False
    )

    course_category: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    elective_group: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    programme_semester: Mapped["ProgrammeSemester"] = relationship(
        back_populates="curriculum_courses"
    )

    course: Mapped["Course"] = relationship(
        back_populates="curriculum_courses"
    )
    course_offerings: Mapped[list["CourseOffering"]] = relationship(
    back_populates="curriculum_course"
  )