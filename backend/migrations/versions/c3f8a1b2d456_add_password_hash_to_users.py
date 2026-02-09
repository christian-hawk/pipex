"""add password_hash to users

Revision ID: c3f8a1b2d456
Revises: 01bdbc29a827
Create Date: 2026-02-08 16:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c3f8a1b2d456'
down_revision: Union[str, Sequence[str], None] = '01bdbc29a827'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('users', sa.Column('password_hash', sa.String(), nullable=True), schema='auth')


def downgrade() -> None:
    op.drop_column('users', 'password_hash', schema='auth')
