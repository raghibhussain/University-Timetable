
from sqlalchemy import (
    ForeignKey,
    String,
    CheckConstraint,
    UniqueConstraint,
    text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class TeachingAssignment(TimestampMixin, Base):
    __tablename__ = "teaching_assignments"

    __table_args__ = (
        UniqueConstraint(
            "teacher_id",
            "course_offering_id",
            name="uq_teacher_course_offering"
        ),
        CheckConstraint(
            "role IN ('Lead', 'Co-Teacher')",
            name="ck_teaching_assignment_role"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    teacher_id: Mapped[int] = mapped_column(
        ForeignKey("teachers.id"),
        nullable=False
    )

    course_offering_id: Mapped[int] = mapped_column(
        ForeignKey("course_offerings.id"),
        nullable=False
    )

    role: Mapped[str] = mapped_column(
        String(20),
        default="Lead",
        server_default=text("'Lead'"),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        server_default=text("true"),
        nullable=False
    )

    teacher: Mapped["Teacher"] = relationship(
        back_populates="teaching_assignments"
    )

    course_offering: Mapped["CourseOffering"] = relationship(
        back_populates="teaching_assignments"
    )
    scheduled_sessions: Mapped[list["ScheduledSession"]] = relationship(
    back_populates="teaching_assignment"
    )
