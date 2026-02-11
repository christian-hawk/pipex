"""add household contact info fields

Revision ID: e7f8a9b0c123
Revises: d4e5f6a7b890
Create Date: 2026-02-09 13:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e7f8a9b0c123'
down_revision: Union[str, Sequence[str], None] = 'd4e5f6a7b890'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add contact information fields to households table."""
    # Add contact info fields to households
    op.add_column('households', sa.Column('primary_phone', sa.String(), nullable=True), schema='external_data')
    op.add_column('households', sa.Column('primary_email', sa.String(), nullable=True), schema='external_data')
    op.add_column('households', sa.Column('address_street', sa.String(), nullable=True), schema='external_data')
    op.add_column('households', sa.Column('address_city', sa.String(), nullable=True), schema='external_data')
    op.add_column('households', sa.Column('address_state', sa.String(), nullable=True), schema='external_data')
    op.add_column('households', sa.Column('address_zip', sa.String(), nullable=True), schema='external_data')


def downgrade() -> None:
    """Remove contact information fields from households table."""
    op.drop_column('households', 'address_zip', schema='external_data')
    op.drop_column('households', 'address_state', schema='external_data')
    op.drop_column('households', 'address_city', schema='external_data')
    op.drop_column('households', 'address_street', schema='external_data')
    op.drop_column('households', 'primary_email', schema='external_data')
    op.drop_column('households', 'primary_phone', schema='external_data')
