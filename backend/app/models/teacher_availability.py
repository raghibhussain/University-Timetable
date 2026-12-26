
from sqlalchemy import (
    ForeignKey,
    String,
    Integer,
    Time,
    CheckConstraint,
    text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import time

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class TeacherAvailability(TimestampMixin, Base):
    __tablename__ = "teacher_availabilities"

    __table_args__ = (
        CheckConstraint(
            "day_of_week BETWEEN 0 AND 5",
            name="ck_teacher_availability_day"
        ),
        CheckConstraint(
            "end_time > start_time",
            name="ck_teacher_availability_time"
        ),
        CheckConstraint(
            "availability_type IN ('Available', 'Unavailable')",
            name="ck_teacher_availability_type"
        ),
        CheckConstraint(
            "start_time >= TIME '08:30:00' AND end_time <= TIME '17:30:00'",
            name="ck_teacher_availability_university_hours"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    teacher_id: Mapped[int] = mapped_column(
        ForeignKey("teachers.id"),
        nullable=False
    )

    day_of_week: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    start_time: Mapped[time] = mapped_column(
        Time,
        nullable=False
    )

    end_time: Mapped[time] = mapped_column(
        Time,
        nullable=False
    )

    availability_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        server_default=text("true"),
        nullable=False
    )

    teacher: Mapped["Teacher"] = relationship(
        back_populates="availabilities"
    )
