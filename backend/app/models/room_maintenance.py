
from datetime import datetime

from sqlalchemy import (
    ForeignKey,
    String,
    Text,
    DateTime,
    CheckConstraint,
    text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class RoomMaintenance(TimestampMixin, Base):
    __tablename__ = "room_maintenances"

    __table_args__ = (
        CheckConstraint(
            "end_datetime > start_datetime",
            name="ck_room_maintenance_datetime"
        ),
        CheckConstraint(
            "maintenance_type IN ('Repair', 'Cleaning', 'Inspection', 'Other')",
            name="ck_room_maintenance_type"
        ),
        CheckConstraint(
            "status IN ('Scheduled', 'In Progress', 'Completed', 'Cancelled')",
            name="ck_room_maintenance_status"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.id"),
        nullable=False
    )

    start_datetime: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    end_datetime: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    maintenance_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="Scheduled",
        server_default=text("'Scheduled'"),
        nullable=False
    )

    room: Mapped["Room"] = relationship(
        back_populates="maintenances"
    )