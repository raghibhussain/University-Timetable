
from sqlalchemy import (
    ForeignKey,
    String,
    CheckConstraint,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class RoomAvailability(TimestampMixin, Base):
    __tablename__ = "room_availabilities"

    __table_args__ = (
        UniqueConstraint(
            "room_id",
            "time_slot_id",
            name="uq_room_availability_slot"
        ),
        CheckConstraint(
            "availability_type IN ('Available', 'Unavailable')",
            name="ck_room_availability_type"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.id"),
        nullable=False
    )

    time_slot_id: Mapped[int] = mapped_column(
        ForeignKey("time_slots.id"),
        nullable=False
    )

    availability_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    room: Mapped["Room"] = relationship(
        back_populates="availabilities"
    )

    time_slot: Mapped["TimeSlot"] = relationship(
        back_populates="room_availabilities"
    )
