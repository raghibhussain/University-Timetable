
from datetime import datetime

from sqlalchemy import (
    ForeignKey,
    String,
    Integer,
    Float,
    Text,
    DateTime,
    CheckConstraint,
    JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class TimetableGeneration(TimestampMixin, Base):
    __tablename__ = "timetable_generation_runs"

    __table_args__ = (
        CheckConstraint(
            "status IN ('Queued', 'Running', 'Succeeded', "
            "'Failed', 'Infeasible', 'Cancelled')",
            name="ck_generation_status"
        ),
        CheckConstraint(
            "duration_ms IS NULL OR duration_ms >= 0",
            name="ck_generation_duration"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    timetable_id: Mapped[int] = mapped_column(
        ForeignKey("timetables.id"),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="Queued",
        nullable=False
    )

    solver_status: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    solver_name: Mapped[str] = mapped_column(
        String(50),
        default="OR-Tools CP-SAT",
        nullable=False
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    duration_ms: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    objective_score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    solver_parameters: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True
    )

    result_summary: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    timetable: Mapped["Timetable"] = relationship(
        back_populates="generation_runs"
    )
