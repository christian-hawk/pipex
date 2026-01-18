from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import text

from src.db.base import Base


class ExportHistory(Base):
    __tablename__ = "export_history"
    __table_args__ = {"schema": "compass"}

    id = Column(UUID(as_uuid=True), primary_key=True)
    report_id = Column(
        UUID(as_uuid=True),
        ForeignKey("compass.snapshots.report_id"),
        nullable=False,
    )
    export_type = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
