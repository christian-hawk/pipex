from sqlalchemy import Column, Integer, UniqueConstraint, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from src.db.base import Base


class HouseholdMember(Base):
    __tablename__ = "household_members"
    __table_args__ = (
        UniqueConstraint("household_id", "client_index", name="uq_household_members_client_index"),
        {"schema": "external_data"},
    )

    household_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.households.household_id"),
        primary_key=True,
    )
    person_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.persons.person_id"),
        primary_key=True,
    )
    client_index = Column(Integer, nullable=True)

    household = relationship("Household", back_populates="members")
    person = relationship("Person", lazy="joined")
