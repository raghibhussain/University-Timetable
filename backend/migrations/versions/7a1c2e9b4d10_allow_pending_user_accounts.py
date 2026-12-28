"""allow pending user accounts without password or profile link

Revision ID: 7a1c2e9b4d10
Revises: 96652828d7ec
Create Date: 2026-12-27 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7a1c2e9b4d10'
down_revision: Union[str, Sequence[str], None] = '96652828d7ec'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column(
        'user_accounts',
        'password_hash',
        existing_type=sa.String(length=255),
        nullable=True,
    )
    op.drop_constraint('ck_user_account_role_link', 'user_accounts', type_='check')
    op.create_check_constraint(
        'ck_user_account_role_link',
        'user_accounts',
        "(role = 'Admin' AND teacher_id IS NULL AND student_id IS NULL) OR "
        "(role = 'Teacher' AND student_id IS NULL) OR "
        "(role = 'Student' AND teacher_id IS NULL)",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint('ck_user_account_role_link', 'user_accounts', type_='check')
    op.create_check_constraint(
        'ck_user_account_role_link',
        'user_accounts',
        "(role = 'Admin' AND teacher_id IS NULL AND student_id IS NULL) OR "
        "(role = 'Teacher' AND teacher_id IS NOT NULL AND student_id IS NULL) OR "
        "(role = 'Student' AND student_id IS NOT NULL AND teacher_id IS NULL)",
    )
    op.alter_column(
        'user_accounts',
        'password_hash',
        existing_type=sa.String(length=255),
        nullable=False,
    )
