"""enforce university scheduling boundaries

Revision ID: a7c82733cc0d
Revises: 1872ea6355b5
Create Date: 2026-12-26 22:47:50.583268

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a7c82733cc0d'
down_revision: Union[str, Sequence[str], None] = '1872ea6355b5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # TIME SLOTS
    op.drop_constraint(
        "ck_time_slot_day",
        "time_slots",
        type_="check"
    )
    op.create_check_constraint(
        "ck_time_slot_day",
        "time_slots",
        "day_of_week BETWEEN 0 AND 5"
    )
    op.create_check_constraint(
        "ck_time_slot_university_hours",
        "time_slots",
        "start_time >= TIME '08:30:00' AND end_time <= TIME '17:30:00'"
    )

    # TEACHER AVAILABILITY
    op.drop_constraint(
        "ck_teacher_availability_day",
        "teacher_availabilities",
        type_="check"
    )
    op.create_check_constraint(
        "ck_teacher_availability_day",
        "teacher_availabilities",
        "day_of_week BETWEEN 0 AND 5"
    )
    op.create_check_constraint(
        "ck_teacher_availability_university_hours",
        "teacher_availabilities",
        "start_time >= TIME '08:30:00' AND end_time <= TIME '17:30:00'"
    )

    # SCHEDULED SESSIONS
    op.drop_constraint(
        "ck_scheduled_session_day",
        "scheduled_sessions",
        type_="check"
    )
    op.create_check_constraint(
        "ck_scheduled_session_day",
        "scheduled_sessions",
        "day_of_week BETWEEN 0 AND 5"
    )
    op.create_check_constraint(
        "ck_scheduled_session_university_hours",
        "scheduled_sessions",
        "start_time >= TIME '08:30:00' AND end_time <= TIME '17:30:00'"
    )

def downgrade() -> None:
    # SCHEDULED SESSIONS
    op.drop_constraint(
        "ck_scheduled_session_university_hours",
        "scheduled_sessions",
        type_="check"
    )
    op.drop_constraint(
        "ck_scheduled_session_day",
        "scheduled_sessions",
        type_="check"
    )
    op.create_check_constraint(
        "ck_scheduled_session_day",
        "scheduled_sessions",
        "day_of_week BETWEEN 0 AND 6"
    )

    # TEACHER AVAILABILITY
    op.drop_constraint(
        "ck_teacher_availability_university_hours",
        "teacher_availabilities",
        type_="check"
    )
    op.drop_constraint(
        "ck_teacher_availability_day",
        "teacher_availabilities",
        type_="check"
    )
    op.create_check_constraint(
        "ck_teacher_availability_day",
        "teacher_availabilities",
        "day_of_week BETWEEN 0 AND 6"
    )

    # TIME SLOTS
    op.drop_constraint(
        "ck_time_slot_university_hours",
        "time_slots",
        type_="check"
    )
    op.drop_constraint(
        "ck_time_slot_day",
        "time_slots",
        type_="check"
    )
    op.create_check_constraint(
        "ck_time_slot_day",
        "time_slots",
        "day_of_week BETWEEN 0 AND 6"
    )
