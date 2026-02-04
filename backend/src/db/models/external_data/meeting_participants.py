"""MeetingParticipant model for external_data schema."""

from sqlalchemy import Column, Index, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from src.db.base import Base


class MeetingParticipant(Base):
    """Junction table linking meetings to persons (participants)."""

    __tablename__ = "meeting_participants"
    __table_args__ = (
        Index("ix_meeting_participants_person_id", "person_id"),
        {"schema": "external_data"},
    )

    meeting_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.meetings.meeting_id"),
        primary_key=True,
    )
    person_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.persons.person_id"),
        primary_key=True,
    )

    meeting = relationship("Meeting", back_populates="participants")
    person = relationship("Person", lazy="joined")
