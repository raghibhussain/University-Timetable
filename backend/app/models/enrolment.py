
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


class Enrolment(TimestampMixin, Base):
    __tablename__ = "enrolments"

    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "course_offering_id",
            name="uq_enrolment_student_offering",
        ),
        CheckConstraint(
            "enrolment_type IN ('Regular', 'Repeat', 'Extra')",
            name="ck_enrolment_type",
        ),
        CheckConstraint(
            "status IN ('Enrolled', 'Dropped', 'Completed')",
            name="ck_enrolment_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id"),
        nullable=False,
    )

    course_offering_id: Mapped[int] = mapped_column(
        ForeignKey("course_offerings.id"),
        nullable=False,
    )

    enrolment_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="Enrolled",
        server_default=text("'Enrolled'"),
        nullable=False,
    )

    student: Mapped["Student"] = relationship(
        back_populates="enrolments"
    )

    course_offering: Mapped["CourseOffering"] = relationship(
        back_populates="enrolments"
    )
