"""add_client_metadata_fields

Revision ID: 0756195b210a
Revises: e7f8a9b0c123
Create Date: 2026-02-09 19:22:30.471722

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0756195b210a'
down_revision: Union[str, Sequence[str], None] = 'd4e5f6a7b890'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add client metadata fields to households and meetings tables."""

    # Add client_since to households table
    op.add_column(
        'households',
        sa.Column('client_since', sa.Date(), nullable=True),
        schema='external_data'
    )

    # Add referral_source to households table
    op.add_column(
        'households',
        sa.Column('referral_source', sa.String(), nullable=True),
        schema='external_data'
    )

    # Add meeting_series to meetings table (for recurring meetings)
    op.add_column(
        'meetings',
        sa.Column('meeting_series', sa.String(), nullable=True),
        schema='external_data'
    )

    # Add meeting_agenda to meetings table
    op.add_column(
        'meetings',
        sa.Column('meeting_agenda', sa.Text(), nullable=True),
        schema='external_data'
    )

    # Add meeting_location to meetings table
    op.add_column(
        'meetings',
        sa.Column('meeting_location', sa.String(), nullable=True),
        schema='external_data'
    )


def downgrade() -> None:
    """Remove client metadata fields."""

    # Remove from meetings table
    op.drop_column('meetings', 'meeting_location', schema='external_data')
    op.drop_column('meetings', 'meeting_agenda', schema='external_data')
    op.drop_column('meetings', 'meeting_series', schema='external_data')

    # Remove from households table
    op.drop_column('households', 'referral_source', schema='external_data')
    op.drop_column('households', 'client_since', schema='external_data')
