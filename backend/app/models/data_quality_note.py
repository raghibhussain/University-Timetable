from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class DataQualityNote(TimestampMixin, Base):
    __tablename__ = "data_quality_notes"

    id: Mapped[int] = mapped_column(primary_key=True)

    programme_id: Mapped[int | None] = mapped_column(
        ForeignKey("programmes.id"),
        nullable=True,
    )

    item: Mapped[str] = mapped_column(String(200), nullable=False)

    note: Mapped[str] = mapped_column(Text, nullable=False)

    programme: Mapped["Programme | None"] = relationship()
