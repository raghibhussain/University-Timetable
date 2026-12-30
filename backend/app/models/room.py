from sqlalchemy import String, Integer, CheckConstraint, UniqueConstraint, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class Room(TimestampMixin, Base):
    __tablename__ = "rooms"

    __table_args__ = (
        UniqueConstraint(
            "building",
            "room_number",
            name="uq_room_building_number"
        ),
        CheckConstraint(
            "capacity IS NULL OR capacity > 0",
            name="ck_room_capacity"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    room_number: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    building: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    room_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    capacity: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    floor: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    equipment: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    other_facilities: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    lab_in_charge: Mapped[str | None] = mapped_column(
        String(120),
        nullable=True
    )

    system_count: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    capacity_note: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        server_default=text("true"),
        nullable=False
    )
    availabilities: Mapped[list["RoomAvailability"]] = relationship(
    back_populates="room"
    )
    maintenances: Mapped[list["RoomMaintenance"]] = relationship(
    back_populates="room"
    )
    scheduled_sessions: Mapped[list["ScheduledSession"]] = relationship(
    back_populates="room"
    )
