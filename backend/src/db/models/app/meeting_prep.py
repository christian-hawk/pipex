from sqlalchemy import Column, String, DateTime, Date, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import text

from src.db.base import Base


class MeetingPrep(Base):
    __tablename__ = "meeting_prep"
    __table_args__ = {"schema": "app"}

    meeting_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.meetings.meeting_id"),
        primary_key=True,
    )
    coach_id = Column(
        UUID(as_uuid=True),
        ForeignKey("auth.users.user_id"),
        nullable=True,
    )
    strategist_id = Column(
        UUID(as_uuid=True),
        ForeignKey("auth.users.user_id"),
        nullable=True,
    )
    meeting_type = Column(String, nullable=True)
    prepared_by_user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("auth.users.user_id"),
        nullable=True,
    )
    reviewed_by_user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("auth.users.user_id"),
        nullable=True,
    )
    prepared_at = Column(DateTime(timezone=True), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    valuation_date_override = Column(Date, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))
