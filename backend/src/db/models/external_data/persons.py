from sqlalchemy import Column, String, DateTime, Date, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import text

from src.db.base import Base


class Person(Base):
    __tablename__ = "persons"
    __table_args__ = {"schema": "external_data"}

    person_id = Column(UUID(as_uuid=True), primary_key=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    dob = Column(Date, nullable=True)
    email = Column(String, nullable=True)
    vulnerability_flag = Column(Boolean, nullable=False, server_default=text("false"))
    tax_sensitive_udf = Column(Boolean, nullable=False, server_default=text("false"))
    is_accounting_client = Column(Boolean, nullable=False, server_default=text("false"))
    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))
