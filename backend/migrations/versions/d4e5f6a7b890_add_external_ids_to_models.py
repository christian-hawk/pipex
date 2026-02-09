"""add external IDs to persons, accounts, households

Revision ID: d4e5f6a7b890
Revises: c3f8a1b2d456
Create Date: 2026-02-08 18:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd4e5f6a7b890'
down_revision: Union[str, Sequence[str], None] = 'c3f8a1b2d456'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # --- persons ---
    op.add_column('persons', sa.Column('redtail_id', sa.String(), nullable=True), schema='external_data')
    op.add_column('persons', sa.Column('orion_key', sa.String(), nullable=True), schema='external_data')
    op.add_column('persons', sa.Column('phone', sa.String(), nullable=True), schema='external_data')
    op.create_index('ix_persons_redtail_id', 'persons', ['redtail_id'], unique=True, schema='external_data',
                     postgresql_where=sa.text('redtail_id IS NOT NULL'))
    op.create_index('ix_persons_orion_key', 'persons', ['orion_key'], unique=True, schema='external_data',
                     postgresql_where=sa.text('orion_key IS NOT NULL'))

    # --- accounts ---
    op.add_column('accounts', sa.Column('external_account_id', sa.String(), nullable=True), schema='external_data')
    op.add_column('accounts', sa.Column('account_type', sa.String(), nullable=True), schema='external_data')
    op.add_column('accounts', sa.Column('is_qualified', sa.Boolean(), nullable=True), schema='external_data')
    op.create_index('ix_accounts_external_id', 'accounts', ['external_account_id'], unique=True, schema='external_data',
                     postgresql_where=sa.text('external_account_id IS NOT NULL'))

    # --- households ---
    op.add_column('households', sa.Column('redtail_household_id', sa.String(), nullable=True), schema='external_data')
    op.create_index('ix_households_redtail_id', 'households', ['redtail_household_id'], unique=True, schema='external_data',
                     postgresql_where=sa.text('redtail_household_id IS NOT NULL'))


def downgrade() -> None:
    op.drop_index('ix_households_redtail_id', table_name='households', schema='external_data')
    op.drop_column('households', 'redtail_household_id', schema='external_data')

    op.drop_index('ix_accounts_external_id', table_name='accounts', schema='external_data')
    op.drop_column('accounts', 'is_qualified', schema='external_data')
    op.drop_column('accounts', 'account_type', schema='external_data')
    op.drop_column('accounts', 'external_account_id', schema='external_data')

    op.drop_index('ix_persons_orion_key', table_name='persons', schema='external_data')
    op.drop_index('ix_persons_redtail_id', table_name='persons', schema='external_data')
    op.drop_column('persons', 'phone', schema='external_data')
    op.drop_column('persons', 'orion_key', schema='external_data')
    op.drop_column('persons', 'redtail_id', schema='external_data')
