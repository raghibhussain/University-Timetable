"""add password setup token to user accounts

Revision ID: c3f9a1d2e4b7
Revises: 7a1c2e9b4d10
Create Date: 2026-12-27 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c3f9a1d2e4b7'
down_revision: Union[str, Sequence[str], None] = '7a1c2e9b4d10'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        'user_accounts',
        sa.Column('setup_token', sa.String(length=255), nullable=True),
    )
    op.add_column(
        'user_accounts',
        sa.Column('setup_token_expires_at', sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index(
        'ix_user_accounts_setup_token',
        'user_accounts',
        ['setup_token'],
        unique=True,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('ix_user_accounts_setup_token', table_name='user_accounts')
    op.drop_column('user_accounts', 'setup_token_expires_at')
    op.drop_column('user_accounts', 'setup_token')
