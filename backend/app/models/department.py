
from sqlalchemy import ForeignKey, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class Department(TimestampMixin, Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)

    faculty_id: Mapped[int] = mapped_column(
        ForeignKey("faculties.id"),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    code: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        server_default=text("true"),
        nullable=False
    )

    faculty: Mapped["Faculty"] = relationship(
        back_populates="departments"
    )

    programmes: Mapped[list["Programme"]] = relationship(
        back_populates="department"
    )
    teachers: Mapped[list["Teacher"]] = relationship(
    back_populates="department"
   )
