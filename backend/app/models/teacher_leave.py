
from datetime import date

from sqlalchemy import (
    ForeignKey,
    String,
    Text,
    Date,
    CheckConstraint,
    text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class TeacherLeave(TimestampMixin, Base):
    __tablename__ = "teacher_leaves"

    __table_args__ = (
        CheckConstraint(
            "end_date >= start_date",
            name="ck_teacher_leave_dates"
        ),
        CheckConstraint(
            "leave_type IN ('Medical', 'Personal', 'Official', 'Other')",
            name="ck_teacher_leave_type"
        ),
        CheckConstraint(
            "status IN ('Pending', 'Approved', 'Rejected')",
            name="ck_teacher_leave_status"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    teacher_id: Mapped[int] = mapped_column(
        ForeignKey("teachers.id"),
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

    leave_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="Pending",
        server_default=text("'Pending'"),
        nullable=False
    )

    teacher: Mapped["Teacher"] = relationship(
        back_populates="leaves"
    )
