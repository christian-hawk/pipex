"""Service layer for activities (meetings) data access."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.db.models.external_data.meetings import Meeting
from src.db.models.external_data.meeting_participants import MeetingParticipant
from src.db.models.external_data.persons import Person
from src.schemas.activity import Activity


def get_activities(
    db: Session,
    page: int,
    limit: int,
    client_email: str | None = None,
    client_id: UUID | None = None,
    household_id: UUID | None = None,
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
    base_query = select(Meeting)

    if client_email or client_id:
        base_query = base_query.join(
            MeetingParticipant,
            Meeting.meeting_id == MeetingParticipant.meeting_id,
        ).join(
            Person,
            MeetingParticipant.person_id == Person.person_id,
        )

    if household_id:
        base_query = base_query.where(Meeting.household_id == household_id)

    if client_email:
        base_query = base_query.where(Person.email == client_email)

    if client_id:
        base_query = base_query.where(Person.person_id == client_id)

    base_query = base_query.distinct()

    count_query = select(func.count()).select_from(base_query.subquery())
    total = db.execute(count_query).scalar() or 0

    offset = (page - 1) * limit
    paginated_query = (
        base_query.order_by(Meeting.meeting_date.desc())
        .offset(offset)
        .limit(limit)
    )

    meetings = db.execute(paginated_query).scalars().all()

    activities = []
    for meeting in meetings:
        client_names = _get_client_names(db, meeting.meeting_id)
        activities.append(
            Activity(
                id=str(meeting.meeting_id),
                household_id=str(meeting.household_id),
                meeting_type=meeting.meeting_type,
                meeting_date=meeting.meeting_date,
                client_names=client_names,
            )
        )

    return activities, total


def _get_client_names(db: Session, meeting_id: UUID) -> list[str]:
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
