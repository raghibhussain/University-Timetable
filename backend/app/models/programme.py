
from sqlalchemy import ForeignKey, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class Programme(TimestampMixin, Base):
    __tablename__ = "programmes"

    id: Mapped[int] = mapped_column(primary_key=True)

    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.id"),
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

    degree_level: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    duration_semesters: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        server_default=text("true"),
        nullable=False
    )

    department: Mapped["Department"] = relationship(
        back_populates="programmes"
    )
    cohorts: Mapped[list["Cohort"]] = relationship(
        back_populates="programme"
    )
    programme_semesters: Mapped[list["ProgrammeSemester"]] = relationship(
    back_populates="programme"
    )