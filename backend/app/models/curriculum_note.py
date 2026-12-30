from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class CurriculumNote(TimestampMixin, Base):
    __tablename__ = "curriculum_notes"

    id: Mapped[int] = mapped_column(primary_key=True)

    programme_id: Mapped[int] = mapped_column(
        ForeignKey("programmes.id"),
        nullable=False,
    )

    semester_label: Mapped[str] = mapped_column(String(50), nullable=False)

    description: Mapped[str] = mapped_column(Text, nullable=False)

    programme: Mapped["Programme"] = relationship()
