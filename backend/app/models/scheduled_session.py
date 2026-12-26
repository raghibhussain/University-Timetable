
from datetime import time

from sqlalchemy import (
    ForeignKey,
    String,
    Time,
    CheckConstraint,
    Index,
    text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class ScheduledSession(TimestampMixin, Base):
    __tablename__ = "scheduled_sessions"

    __table_args__ = (
        CheckConstraint(
            "day_of_week BETWEEN 0 AND 5",
            name="ck_scheduled_session_day"
        ),
        CheckConstraint(
            "end_time > start_time",
            name="ck_scheduled_session_time"
        ),
        CheckConstraint(
            "session_type IN ('Lecture', 'Practical', 'Tutorial', "
            "'Seminar', 'Project', 'Other')",
            name="ck_scheduled_session_type"
        ),
        CheckConstraint(
        "start_time >= TIME '08:30:00' AND end_time <= TIME '17:30:00'",
        name="ck_scheduled_session_university_hours"
        ),
        Index(
            "ix_scheduled_session_timetable_day",
            "timetable_id",
            "day_of_week"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    timetable_id: Mapped[int] = mapped_column(
        ForeignKey("timetables.id"),
        nullable=False
    )

    course_offering_id: Mapped[int] = mapped_column(
        ForeignKey("course_offerings.id"),
        nullable=False
    )

    teaching_assignment_id: Mapped[int | None] = mapped_column(
        ForeignKey("teaching_assignments.id"),
        nullable=True
    )

    room_id: Mapped[int | None] = mapped_column(
        ForeignKey("rooms.id"),
        nullable=True
    )

    day_of_week: Mapped[int] = mapped_column(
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

    session_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    timetable: Mapped["Timetable"] = relationship(
        back_populates="scheduled_sessions"
    )

    course_offering: Mapped["CourseOffering"] = relationship(
        back_populates="scheduled_sessions"
    )

    teaching_assignment: Mapped["TeachingAssignment | None"] = relationship(
        back_populates="scheduled_sessions"
    )

    room: Mapped["Room | None"] = relationship(
        back_populates="scheduled_sessions"
    )
