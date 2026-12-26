
from datetime import datetime

from sqlalchemy import (
    ForeignKey,
    String,
    Integer,
    DateTime,
    CheckConstraint,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class Timetable(TimestampMixin, Base):
    __tablename__ = "timetables"

    __table_args__ = (
        UniqueConstraint(
            "academic_term_id",
            "version_number",
            name="uq_timetable_term_version"
        ),
        CheckConstraint(
            "version_number >= 1",
            name="ck_timetable_version"
        ),
        CheckConstraint(
            "status IN ('Draft', 'Published', 'Archived')",
            name="ck_timetable_status"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    academic_term_id: Mapped[int] = mapped_column(
        ForeignKey("academic_terms.id"),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    version_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="Draft",
        nullable=False
    )

    generated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    academic_term: Mapped["AcademicTerm"] = relationship(
        back_populates="timetables"
    )
    scheduled_sessions: Mapped[list["ScheduledSession"]] = relationship(
    back_populates="timetable"
    )
    generation_runs: Mapped[list["TimetableGeneration"]] = relationship(
    back_populates="timetable"
    )
    change_logs: Mapped[list["TimetableChangeLog"]] = relationship(
    back_populates="timetable"
    )
