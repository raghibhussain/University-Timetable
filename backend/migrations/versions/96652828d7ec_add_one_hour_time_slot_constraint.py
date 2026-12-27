"""add one hour time slot constraint

Revision ID: 96652828d7ec
Revises: 00bfeb322e4e
Create Date: 2026-12-27 16:41:05.671522

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '96652828d7ec'
down_revision: Union[str, Sequence[str], None] = '00bfeb322e4e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_time_slot_one_hour",
        "time_slots",
        "end_time = start_time + INTERVAL '1 hour'",
    )

def downgrade() -> None:
    op.drop_constraint(
        "ck_time_slot_one_hour",
        "time_slots",
        type_="check",
    )
