
from sqlalchemy import (
    ForeignKey,
    String,
    CheckConstraint,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class StudentTermRegistration(TimestampMixin, Base):
    __tablename__ = "student_term_registrations"

    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "academic_term_id",
            name="uq_student_academic_term"
        ),
        CheckConstraint(
            "status IN ('Registered', 'On Leave', 'Completed', 'Withdrawn')",
            name="ck_student_term_registration_status"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id"),
        nullable=False
    )

    academic_term_id: Mapped[int] = mapped_column(
        ForeignKey("academic_terms.id"),
        nullable=False
    )

    programme_semester_id: Mapped[int] = mapped_column(
        ForeignKey("programme_semesters.id"),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="Registered",
        server_default=text("'Registered'"),
        nullable=False
    )

    student: Mapped["Student"] = relationship(
        back_populates="term_registrations"
    )

    academic_term: Mapped["AcademicTerm"] = relationship(
        back_populates="student_registrations"
    )

    programme_semester: Mapped["ProgrammeSemester"] = relationship(
        back_populates="student_registrations"
    )
