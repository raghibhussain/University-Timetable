from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class SourceUrl(TimestampMixin, Base):
    __tablename__ = "source_urls"

    id: Mapped[int] = mapped_column(primary_key=True)

    category: Mapped[str] = mapped_column(String(50), nullable=False)

    label: Mapped[str] = mapped_column(String(200), nullable=False)

    url: Mapped[str] = mapped_column(String(500), nullable=False)
