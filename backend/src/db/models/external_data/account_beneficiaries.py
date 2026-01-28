from sqlalchemy import Column, Numeric, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

from src.db.base import Base


class AccountBeneficiary(Base):
    __tablename__ = "account_beneficiaries"
    __table_args__ = {"schema": "external_data"}

    account_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.accounts.account_id"),
        primary_key=True,
    )
    person_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.persons.person_id"),
        primary_key=True,
    )
    share_pct = Column(Numeric(5, 2), nullable=True)
