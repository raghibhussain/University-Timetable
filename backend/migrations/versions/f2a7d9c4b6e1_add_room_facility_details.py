"""add room facility details and allow unpublished capacity

Revision ID: f2a7d9c4b6e1
Revises: e5b7c9d1f2a3
Create Date: 2026-12-30 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f2a7d9c4b6e1'
down_revision: Union[str, Sequence[str], None] = 'e5b7c9d1f2a3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('rooms', sa.Column('name', sa.String(length=150), nullable=True))
    op.add_column('rooms', sa.Column('description', sa.Text(), nullable=True))
    op.add_column('rooms', sa.Column('equipment', sa.Text(), nullable=True))
    op.add_column('rooms', sa.Column('other_facilities', sa.Text(), nullable=True))
    op.add_column('rooms', sa.Column('lab_in_charge', sa.String(length=120), nullable=True))
    op.add_column('rooms', sa.Column('system_count', sa.Integer(), nullable=True))
    op.add_column('rooms', sa.Column('capacity_note', sa.Text(), nullable=True))

    op.alter_column('rooms', 'capacity', existing_type=sa.Integer(), nullable=True)
    op.drop_constraint('ck_room_capacity', 'rooms', type_='check')
    op.create_check_constraint(
        'ck_room_capacity',
        'rooms',
        'capacity IS NULL OR capacity > 0',
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint('ck_room_capacity', 'rooms', type_='check')
    op.create_check_constraint(
        'ck_room_capacity',
        'rooms',
        'capacity > 0',
    )
    op.alter_column('rooms', 'capacity', existing_type=sa.Integer(), nullable=False)

    op.drop_column('rooms', 'capacity_note')
    op.drop_column('rooms', 'system_count')
    op.drop_column('rooms', 'lab_in_charge')
    op.drop_column('rooms', 'other_facilities')
    op.drop_column('rooms', 'equipment')
    op.drop_column('rooms', 'description')
    op.drop_column('rooms', 'name')
