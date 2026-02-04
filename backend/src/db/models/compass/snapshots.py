from sqlalchemy import Column, String, DateTime, Index, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import text

from src.db.base import Base


class CompassSnapshot(Base):
    __tablename__ = "snapshots"
    __table_args__ = (
        Index("ix_snapshots_meeting_id", "meeting_id"),
        Index("ix_snapshots_meeting_status", "meeting_id", "status"),
        {"schema": "compass"},
    )

    report_id = Column(UUID(as_uuid=True), primary_key=True)
    meeting_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.meetings.meeting_id"),
        nullable=False,
    )

    trigger_type = Column(String, nullable=False)
    status = Column(String, nullable=False)

    created_by = Column(
        UUID(as_uuid=True),
        ForeignKey("auth.users.user_id"),
        nullable=True,
    )
    last_edited_by = Column(
        UUID(as_uuid=True),
        ForeignKey("auth.users.user_id"),
        nullable=True,
    )
    finalized_by = Column(
        UUID(as_uuid=True),
        ForeignKey("auth.users.user_id"),
        nullable=True,
    )
    finalized_at = Column(DateTime(timezone=True))

    pdf_url = Column(String)
    payload = Column(JSONB, nullable=False)

    generated_at = Column(DateTime(timezone=True), server_default=text("now()"))
    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))
