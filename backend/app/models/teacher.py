from sqlalchemy import String, Text, ForeignKey, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class Teacher(TimestampMixin, Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(primary_key=True)

    department_id: Mapped[int | None] = mapped_column(
    ForeignKey("departments.id"),
    nullable=True
    )

    employee_id: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False
    )

    phone: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    designation: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    qualification: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True
    )

    specialization: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        server_default=text("true"),
        nullable=False
    )
    department: Mapped["Department | None"] = relationship(
    back_populates="teachers"
    )
    teaching_assignments: Mapped[list["TeachingAssignment"]] = relationship(
    back_populates="teacher"
    )
    availabilities: Mapped[list["TeacherAvailability"]] = relationship(
    back_populates="teacher"
    )
    leaves: Mapped[list["TeacherLeave"]] = relationship(
    back_populates="teacher"
    )
    user_account: Mapped["UserAccount | None"] = relationship(
    back_populates="teacher",
    uselist=False
    )
    preference: Mapped["TeacherPreference | None"] = relationship(
    back_populates="teacher",
    uselist=False
    )
    
