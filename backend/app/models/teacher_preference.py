
from sqlalchemy import (
    ForeignKey,
    String,
    Integer,
    Boolean,
    CheckConstraint,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class TeacherPreference(TimestampMixin, Base):
    __tablename__ = "teacher_preferences"

    __table_args__ = (
        UniqueConstraint(
            "teacher_id",
            name="uq_teacher_preference"
        ),
        CheckConstraint(
            "preferred_period IN ('Morning', 'Afternoon', 'Evening', 'Any')",
            name="ck_teacher_preferred_period"
        ),
        CheckConstraint(
            "max_daily_hours IS NULL OR "
            "(max_daily_hours > 0 AND max_daily_hours <= 24)",
            name="ck_teacher_max_daily_hours"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    teacher_id: Mapped[int] = mapped_column(
        ForeignKey("teachers.id"),
        nullable=False
    )

    preferred_period: Mapped[str] = mapped_column(
        String(20),
        default="Any",
        server_default=text("'Any'"),
        nullable=False
    )

    max_daily_hours: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    avoid_consecutive_classes: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False
    )

    prefer_consecutive_classes: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False
    )

    notes: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    teacher: Mapped["Teacher"] = relationship(
        back_populates="preference"
    )
