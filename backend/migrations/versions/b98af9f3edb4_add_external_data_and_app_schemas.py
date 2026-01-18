"""add external_data and app schemas

Revision ID: b98af9f3edb4
Revises: 5088a3720060
Create Date: 2026-01-18 22:32:24.236691

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b98af9f3edb4'
down_revision: Union[str, Sequence[str], None] = '5088a3720060'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS external_data")
    op.execute("CREATE SCHEMA IF NOT EXISTS app")


def downgrade() -> None:
    op.execute("DROP SCHEMA IF EXISTS app CASCADE")
    op.execute("DROP SCHEMA IF EXISTS external_data CASCADE")
