
from sqlalchemy import String, ForeignKey, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class Student(TimestampMixin, Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)

    cohort_id: Mapped[int] = mapped_column(
        ForeignKey("cohorts.id"),
        nullable=False
    )

    student_number: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    email: Mapped[str | None] = mapped_column(
        String(150),
        unique=True,
        nullable=True
    )

    phone: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        server_default=text("true"),
        nullable=False
    )

    cohort: Mapped["Cohort"] = relationship(
        back_populates="students"
    )
    enrolments: Mapped[list["Enrolment"]] = relationship(
    back_populates="student"
    )
    user_account: Mapped["UserAccount | None"] = relationship(
    back_populates="student",
    uselist=False
    )
    term_registrations: Mapped[list["StudentTermRegistration"]] = relationship(
    back_populates="student"
    )