from datetime import datetime

from sqlalchemy import (
    ForeignKey,
    String,
    Boolean,
    DateTime,
    CheckConstraint,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.base import TimestampMixin


class UserAccount(TimestampMixin, Base):
    __tablename__ = "user_accounts"

    __table_args__ = (
        UniqueConstraint("teacher_id", name="uq_user_teacher"),
        UniqueConstraint("student_id", name="uq_user_student"),
        CheckConstraint(
            "role IN ('Admin', 'Teacher', 'Student')",
            name="ck_user_account_role"
        ),
        CheckConstraint(
            "(role = 'Admin' AND teacher_id IS NULL AND student_id IS NULL) OR "
            "(role = 'Teacher' AND student_id IS NULL) OR "
            "(role = 'Student' AND teacher_id IS NULL)",
            name="ck_user_account_role_link"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    email: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False
    )

    # NULL until the user sets a password from the emailed setup link.
    password_hash: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    # Random one-time token sent in the setup email. Cleared after the password is set.
    setup_token: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
        index=True
    )

    setup_token_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    teacher_id: Mapped[int | None] = mapped_column(
        ForeignKey("teachers.id"),
        nullable=True
    )

    student_id: Mapped[int | None] = mapped_column(
        ForeignKey("students.id"),
        nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=text("true"),
        nullable=False
    )

    last_login: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    teacher: Mapped["Teacher | None"] = relationship(
        back_populates="user_account"
    )

    student: Mapped["Student | None"] = relationship(
        back_populates="user_account"
    )
