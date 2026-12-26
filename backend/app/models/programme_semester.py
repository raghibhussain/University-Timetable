
from sqlalchemy import (
    ForeignKey,
    Integer,
    UniqueConstraint,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class ProgrammeSemester(TimestampMixin, Base):
    __tablename__ = "programme_semesters"

    __table_args__ = (
        UniqueConstraint(
            "programme_id",
            "semester_number",
            name="uq_programme_semester_number"
        ),
        CheckConstraint(
            "semester_number >= 1",
            name="ck_programme_semester_number"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    programme_id: Mapped[int] = mapped_column(
        ForeignKey("programmes.id"),
        nullable=False
    )

    semester_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    programme: Mapped["Programme"] = relationship(
        back_populates="programme_semesters"
    )
    curriculum_courses: Mapped[list["CurriculumCourse"]] = relationship(
    back_populates="programme_semester"
    )
    student_registrations: Mapped[list["StudentTermRegistration"]] = relationship(
    back_populates="programme_semester"
    )
