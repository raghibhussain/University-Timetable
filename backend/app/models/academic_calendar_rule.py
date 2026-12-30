from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class AcademicCalendarRule(TimestampMixin, Base):
    __tablename__ = "academic_calendar_rules"

    id: Mapped[int] = mapped_column(primary_key=True)

    component: Mapped[str] = mapped_column(String(100), nullable=False)

    rule: Mapped[str] = mapped_column(Text, nullable=False)

    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
