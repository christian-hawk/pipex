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

    # Wrap everything in try-catch to ensure we never return 500 errors
    try:
        # Use client_id or household_id to get activities from Redtail
        contact_id = str(client_id) if client_id else str(household_id) if household_id else None

        # Try to get data from Redtail, fallback to database if unavailable
        redtail_activities = []
        if contact_id:
            try:
                redtail_activities = get_redtail_service().get_activities_from_redtail(contact_id)
            except Exception as e:
                logger.warning(f"Redtail unavailable for activities, using database: {e}")
                # Fallback to database
                try:
                    return _get_activities_from_db(db, page, limit, client_email, client_id, household_id)
                except Exception as db_error:
                    logger.error(f"Database fallback also failed: {db_error}")
                    # Return empty result rather than crashing
                    return [], 0
        else:
            logger.info("No contact_id or household_id provided, querying database")
            try:
                return _get_activities_from_db(db, page, limit, client_email, client_id, household_id)
            except Exception as db_error:
                logger.error(f"Database query failed: {db_error}")
                # Return empty result rather than crashing
                return [], 0

        if not redtail_activities:
            logger.info(f"No activities found in Redtail for contact {contact_id}, trying database")
            try:
                return _get_activities_from_db(db, page, limit, client_email, client_id, household_id)
            except Exception as db_error:
                logger.error(f"Database fallback failed: {db_error}")
                # Return empty result rather than crashing
                return [], 0

        logger.info(f"Found {len(redtail_activities)} activities from Redtail for contact {contact_id}")

        # Sort by date (newest first)
        redtail_activities = sorted(redtail_activities, key=lambda x: x.get("meeting_date", ""), reverse=True)

        total = len(redtail_activities)

        # Apply pagination
        offset = (page - 1) * limit
        paginated_activities = redtail_activities[offset:offset + limit]

        # Convert to Activity objects
        activities = []
        for a in paginated_activities:
            try:
                activities.append(Activity(
                    id=a.get("id", str(uuid.uuid4())),
                    household_id=a.get("household_id", ""),
                    meeting_type=a.get("meeting_type", "Meeting"),
                    meeting_date=a.get("meeting_date", datetime.now().isoformat()),
                    client_names=a.get("client_names", [])
                ))
            except Exception as conversion_error:
                logger.warning(f"Failed to convert activity to schema: {conversion_error}")
                continue

        return activities, total

    except Exception as e:
        # Catch-all to prevent 500 errors
        logger.error(f"Unexpected error in get_activities: {e}", exc_info=True)
        return [], 0


def _get_activities_from_db(
    db: Session,
    page: int,
    limit: int,
    client_email: str | None = None,
    client_id: str | None = None,
    household_id: str | None = None,
) -> tuple[list[Activity], int]:
    """Get activities from database when Redtail is unavailable.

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
    query = select(Meeting)

    # Apply filters
    if household_id:
        query = query.where(Meeting.household_id == household_id)
    elif client_id:
        # Find meetings for households that include this client
        query = query.join(MeetingParticipant).where(MeetingParticipant.person_id == client_id)
    elif client_email:
        # Find meetings for households that include a person with this email
        query = query.join(MeetingParticipant).join(Person).where(Person.email == client_email)

    # Get total count
    total_query = select(func.count()).select_from(query.subquery())
    total = db.execute(total_query).scalar() or 0

    # Apply sorting and pagination
    offset = (page - 1) * limit
    query = query.order_by(Meeting.meeting_date.desc()).offset(offset).limit(limit)

    meetings_db = db.execute(query).scalars().all()

    # Convert to Activity objects
    activities = [
        Activity(
            id=str(m.meeting_id),
            household_id=str(m.household_id),
            meeting_type=m.meeting_type or "Meeting",
            meeting_date=m.meeting_date.isoformat() if m.meeting_date else datetime.now().isoformat(),
            client_names=_get_client_names(db, str(m.meeting_id))
        )
        for m in meetings_db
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
