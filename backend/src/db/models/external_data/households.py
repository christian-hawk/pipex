from sqlalchemy import Column, String, DateTime, Numeric, Date, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import text

from src.db.base import Base


class Household(Base):
    __tablename__ = "households"
    __table_args__ = (
        Index("ix_households_redtail_id", "redtail_household_id", unique=True, postgresql_where=text("redtail_household_id IS NOT NULL")),
        {"schema": "external_data"},
    )

    household_id = Column(UUID(as_uuid=True), primary_key=True)
    redtail_household_id = Column(String, nullable=True)
    name = Column(String, nullable=False)
    net_worth = Column(Numeric(15, 2), nullable=True)
    primary_residence_value = Column(Numeric(15, 2), nullable=True)
    risk_tolerance = Column(String, nullable=True)

    # Contact information - commented out until Phase 2 migration runs
    # primary_phone = Column(String, nullable=True)
    # primary_email = Column(String, nullable=True)
    # address_street = Column(String, nullable=True)
    # address_city = Column(String, nullable=True)
    # address_state = Column(String, nullable=True)
    # address_zip = Column(String, nullable=True)

    # Client metadata
    client_since = Column(Date, nullable=True)
    referral_source = Column(String, nullable=True)

    # Phase 2: Additional demographics and advisor information - commented out until migration runs
    # marital_status = Column(String, nullable=True)
    # gender = Column(String, nullable=True)
    # referred_by = Column(String, nullable=True)
    # servicing_advisor = Column(String, nullable=True)
    # writing_advisor = Column(String, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))

    members = relationship(
        "HouseholdMember",
        back_populates="household",
        lazy="selectin",
    )
