from sqlalchemy import Column, String, DateTime, Numeric, Text, Boolean, Index, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import text

from src.db.base import Base


class Account(Base):
    __tablename__ = "accounts"
    __table_args__ = (
        Index("ix_accounts_household_id", "household_id"),
        Index("ix_accounts_owner_id", "owner_id"),
        Index("ix_accounts_external_id", "external_account_id", unique=True, postgresql_where=text("external_account_id IS NOT NULL")),
        {"schema": "external_data"},
    )

    account_id = Column(UUID(as_uuid=True), primary_key=True)
    external_account_id = Column(String, nullable=True)
    account_type = Column(String, nullable=True)
    is_qualified = Column(Boolean, nullable=True)
    household_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.households.household_id"),
        nullable=False,
    )
    owner_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.persons.person_id"),
        nullable=False,
    )
    name = Column(String, nullable=False)
    balance = Column(Numeric(15, 2), nullable=False)
    cumulative_distributions = Column(Numeric(15, 2), server_default=text("0"))
    beneficiaries_text = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))
