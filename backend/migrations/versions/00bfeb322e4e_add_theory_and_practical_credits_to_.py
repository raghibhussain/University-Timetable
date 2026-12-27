
"""add theory and practical credits to courses

Revision ID: 00bfeb322e4e
Revises: a7c82733cc0d
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '00bfeb322e4e'
down_revision: Union[str, Sequence[str], None] = 'a7c82733cc0d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'courses',
        sa.Column('theory_credit_hours', sa.Numeric(3, 1), nullable=False)
    )

    op.add_column(
        'courses',
        sa.Column('practical_credit_hours', sa.Numeric(3, 1), nullable=False)
    )

    op.create_check_constraint(
        'ck_course_theory_credits',
        'courses',
        'theory_credit_hours >= 0'
    )

    op.create_check_constraint(
        'ck_course_practical_credits',
        'courses',
        'practical_credit_hours >= 0'
    )

    op.create_check_constraint(
        'ck_course_credit_breakdown',
        'courses',
        'credit_hours = theory_credit_hours + practical_credit_hours'
    )


def downgrade() -> None:
    op.drop_constraint(
        'ck_course_credit_breakdown',
        'courses',
        type_='check'
    )

    op.drop_constraint(
        'ck_course_practical_credits',
        'courses',
        type_='check'
    )

    op.drop_constraint(
        'ck_course_theory_credits',
        'courses',
        type_='check'
    )

    op.drop_column('courses', 'practical_credit_hours')
    op.drop_column('courses', 'theory_credit_hours')
