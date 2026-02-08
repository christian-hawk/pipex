"""SQLAlchemy model for household planning documents."""

from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import text

from src.db.base import Base


class HouseholdDocument(Base):
    __tablename__ = "household_documents"
    __table_args__ = {"schema": "app"}

    document_id = Column(UUID(as_uuid=True), primary_key=True)
    household_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.households.household_id"),
        nullable=False,
    )
    name = Column(String, nullable=False)
    doc_type = Column(String, nullable=True)
    uri = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))
