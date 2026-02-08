from sqlalchemy import Boolean, Column, DateTime, Date, Integer, Numeric, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import text

from src.db.base import Base


class HouseholdPlanning(Base):
    __tablename__ = "household_planning"
    __table_args__ = {"schema": "app"}

    household_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.households.household_id"),
        primary_key=True,
    )
    values_as_of = Column(Date, nullable=True)
    income_years = Column(Integer, nullable=True)
    withdrawal_rate = Column(Numeric(5, 2), nullable=True)
    financial_goals = Column(Text, nullable=True)
    income_need_travel = Column(Numeric(15, 2), nullable=True)
    other_goals_notes = Column(Text, nullable=True)
    income_explanation = Column(Text, nullable=True)
    wealth_coach_notes = Column(Text, nullable=True)
    comfort_spectrum_on_file = Column(Boolean, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))
