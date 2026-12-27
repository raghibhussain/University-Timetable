
from datetime import time

from sqlalchemy import (
    String,
    Integer,
    Time,
    CheckConstraint,
    UniqueConstraint,
    text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class TimeSlot(TimestampMixin, Base):
    __tablename__ = "time_slots"

    __table_args__ = (
        UniqueConstraint(
            "day_of_week",
            "start_time",
            "end_time",
            name="uq_time_slot_day_time"
        ),
        CheckConstraint(
            "day_of_week BETWEEN 0 AND 5",
            name="ck_time_slot_day"
        ),
        CheckConstraint(
            "start_time >= TIME '08:30:00' AND end_time <= TIME '17:30:00'",
            name="ck_time_slot_university_hours"
        ),
        CheckConstraint(
            "end_time > start_time",
            name="ck_time_slot_time_range"
        ),
        CheckConstraint(
            "end_time = start_time + INTERVAL '1 hour'",
            name="ck_time_slot_one_hour"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    day_of_week: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    label: Mapped[str] = mapped_column(
        String(50),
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

    is_active: Mapped[bool] = mapped_column(
        default=True,
        server_default=text("true"),
        nullable=False
    )
    room_availabilities: Mapped[list["RoomAvailability"]] = relationship(
    back_populates="time_slot"
    )
