from sqlalchemy import Column, String, DateTime, Integer, Text, Index, UniqueConstraint, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import text

from src.db.base import Base


class Topic(Base):
    __tablename__ = "topics"
    __table_args__ = (
        Index("ix_topics_meeting_id", "meeting_id"),
        UniqueConstraint("meeting_id", "order_index", name="uq_topics_meeting_order"),
        {"schema": "app"},
    )

    topic_id = Column(UUID(as_uuid=True), primary_key=True)
    meeting_id = Column(
        UUID(as_uuid=True),
        ForeignKey("external_data.meetings.meeting_id"),
        nullable=False,
    )
    order_index = Column(Integer, nullable=False)
    topic_title = Column(String, nullable=False)
    topic_body = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))
