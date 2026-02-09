from sqlalchemy import Column, String, DateTime, Numeric, Index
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
    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))

    members = relationship(
        "HouseholdMember",
        back_populates="household",
        lazy="selectin",
    )
