"""Meeting model for external_data schema."""

from sqlalchemy import Column, String, DateTime, Date, Text, Index, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import text

from src.db.base import Base


class Meeting(Base):
    """Represents a meeting/activity in the external_data schema."""

    __tablename__ = "meetings"
    __table_args__ = (
        Index("ix_meetings_household_id", "household_id"),
        Index("ix_meetings_meeting_date", "meeting_date"),
        {"schema": "external_data"},
    )

    meeting_id = Column(UUID(as_uuid=True), primary_key=True)
    household_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.households.household_id"),
        nullable=False,
    )
    meeting_type = Column(String, nullable=False)
    external_event_id = Column(String, nullable=True)
    organizer_email = Column(String, nullable=True)
    meeting_date = Column(Date, nullable=False)
    team_notes = Column(Text, nullable=True)

    # Meeting metadata
    meeting_series = Column(String, nullable=True)  # For recurring meetings
    meeting_agenda = Column(Text, nullable=True)
    meeting_location = Column(String, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))

    participants = relationship(
        "MeetingParticipant",
        back_populates="meeting",
        lazy="selectin",
    )
