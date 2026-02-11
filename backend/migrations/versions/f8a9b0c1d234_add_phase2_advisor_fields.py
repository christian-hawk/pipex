"""add_phase2_advisor_fields

Revision ID: f8a9b0c1d234
Revises: 0756195b210a
Create Date: 2026-02-10 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f8a9b0c1d234'
down_revision: Union[str, Sequence[str], None] = '0756195b210a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add Phase 2 advisor and demographic fields to households table."""

    # Add marital_status to households table
    op.add_column(
        'households',
        sa.Column('marital_status', sa.String(), nullable=True),
        schema='external_data'
    )

    # Add gender to households table (household-level for primary contact)
    op.add_column(
        'households',
        sa.Column('gender', sa.String(), nullable=True),
        schema='external_data'
    )

    # Add referred_by to households table
    op.add_column(
        'households',
        sa.Column('referred_by', sa.String(), nullable=True),
        schema='external_data'
    )

    # Add servicing_advisor to households table
    op.add_column(
        'households',
        sa.Column('servicing_advisor', sa.String(), nullable=True),
        schema='external_data'
    )

    # Add writing_advisor to households table
    op.add_column(
        'households',
        sa.Column('writing_advisor', sa.String(), nullable=True),
        schema='external_data'
    )


def downgrade() -> None:
    """Remove Phase 2 advisor and demographic fields."""

    # Remove from households table
    op.drop_column('households', 'writing_advisor', schema='external_data')
    op.drop_column('households', 'servicing_advisor', schema='external_data')
    op.drop_column('households', 'referred_by', schema='external_data')
    op.drop_column('households', 'gender', schema='external_data')
    op.drop_column('households', 'marital_status', schema='external_data')
