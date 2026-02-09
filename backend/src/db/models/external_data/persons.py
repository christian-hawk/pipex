from sqlalchemy import Column, String, DateTime, Date, Boolean, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import text

from src.db.base import Base


class Person(Base):
    __tablename__ = "persons"
    __table_args__ = (
        Index("ix_persons_redtail_id", "redtail_id", unique=True, postgresql_where=text("redtail_id IS NOT NULL")),
        Index("ix_persons_orion_key", "orion_key", unique=True, postgresql_where=text("orion_key IS NOT NULL")),
        {"schema": "external_data"},
    )

    person_id = Column(UUID(as_uuid=True), primary_key=True)
    redtail_id = Column(String, nullable=True)
    orion_key = Column(String, nullable=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    dob = Column(Date, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    vulnerability_flag = Column(Boolean, nullable=False, server_default=text("false"))
    tax_sensitive_udf = Column(Boolean, nullable=False, server_default=text("false"))
    is_accounting_client = Column(Boolean, nullable=False, server_default=text("false"))
    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))
