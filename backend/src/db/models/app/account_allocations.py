from sqlalchemy import Column, DateTime, Date, Numeric, UniqueConstraint, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import text

from src.db.base import Base


class AccountAllocation(Base):
    __tablename__ = "account_allocations"
    __table_args__ = (
        UniqueConstraint("account_id", "effective_date", name="uq_account_allocations_account_date"),
        {"schema": "app"},
    )

    allocation_id = Column(UUID(as_uuid=True), primary_key=True)
    account_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.accounts.account_id"),
        nullable=False,
    )
    effective_date = Column(Date, nullable=False)
    income_pct = Column(Numeric(5, 2), nullable=False)
    growth_pct = Column(Numeric(5, 2), nullable=False)
    reserve_pct = Column(Numeric(5, 2), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))
