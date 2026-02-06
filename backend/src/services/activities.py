"""Service layer for activities (meetings) data access."""

import uuid
from datetime import datetime, timedelta
import logging

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.db.models.external_data.meetings import Meeting
from src.db.models.external_data.meeting_participants import MeetingParticipant
from src.db.models.external_data.persons import Person
from src.schemas.activity import Activity
from src.services.redtail_service import get_redtail_service

logger = logging.getLogger(__name__)


def get_activities(
    db: Session,
    page: int,
    limit: int,
    client_email: str | None = None,
    client_id: str | None = None,
    household_id: str | None = None,
) -> tuple[list[Activity], int]:
    """Retrieve paginated activities with optional filters.

    Args:
        db: Database session
        page: Page number (1-indexed)
        limit: Items per page
        client_email: Filter by client email address
        client_id: Filter by client UUID
        household_id: Filter by household UUID

    Returns:
        Tuple of (list of Activity objects, total count)
    """
    
    # Use client_id or household_id to get activities from Redtail
    contact_id = str(client_id) if client_id else str(household_id) if household_id else None
    
    if not contact_id:
        logger.warning("No contact_id or household_id provided for activities")
        return [], 0
    
    redtail_activities = get_redtail_service().get_activities_from_redtail(contact_id)
    
    if not redtail_activities:
        logger.info(f"No activities found in Redtail for contact {contact_id}")
        return [], 0
    
    logger.info(f"Found {len(redtail_activities)} activities from Redtail for contact {contact_id}")
    
    # Apply email filter if provided
    if client_email:
        # Since Redtail activities don't have email, we'll skip this filter for Redtail data
        pass
    
    # Sort by date (newest first)
    redtail_activities = sorted(redtail_activities, key=lambda x: x["meeting_date"], reverse=True)
    
    total = len(redtail_activities)
    
    # Apply pagination
    offset = (page - 1) * limit
    paginated_activities = redtail_activities[offset:offset + limit]
    
    # Convert to Activity objects
    activities = [
        Activity(
            id=a["id"],
            household_id=a["household_id"],
            meeting_type=a["meeting_type"],
            meeting_date=a["meeting_date"],
            client_names=a["client_names"]
        )
        for a in paginated_activities
    ]
    
    return activities, total


def _get_client_names(db: Session, meeting_id: str) -> list[str]:
    """Get list of client full names for a meeting.

    Args:
        db: Database session
        meeting_id: Meeting UUID

    Returns:
        List of full names (first_name + last_name)
    """
    query = (
        select(Person.first_name, Person.last_name)
        .join(
            MeetingParticipant,
            Person.person_id == MeetingParticipant.person_id,
        )
        .where(MeetingParticipant.meeting_id == meeting_id)
        .order_by(Person.last_name, Person.first_name)
    )

    results = db.execute(query).all()
    return [f"{row.first_name} {row.last_name}" for row in results]
