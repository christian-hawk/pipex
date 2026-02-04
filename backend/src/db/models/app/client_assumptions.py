from sqlalchemy import Column, String, DateTime, Date, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import text

from src.db.base import Base


class ClientAssumption(Base):
    __tablename__ = "client_assumptions"
    __table_args__ = {"schema": "app"}

    person_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.persons.person_id"),
        primary_key=True,
    )
    dor = Column(Date, nullable=True)
    mortality_assumption = Column(String, nullable=True)
    estate_done_through_evexia = Column(Boolean, nullable=False, server_default=text("false"))
    docs_on_file = Column(Boolean, nullable=False, server_default=text("false"))
    poa_active = Column(Boolean, nullable=False, server_default=text("false"))
    diminished_capacity = Column(Boolean, nullable=False, server_default=text("false"))
    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))
