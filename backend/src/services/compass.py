"""Compass business logic for creating and managing compass reports."""

from uuid import UUID

from sqlalchemy.orm import Session

from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.meetings import Meeting


class ActivityNotFoundError(Exception):

    def __init__(self, activity_id: UUID) -> None:
        self.activity_id = activity_id
        super().__init__(f"Activity not found: {activity_id}")


class CompassAlreadyExistsError(Exception):

    def __init__(self, meeting_id: UUID) -> None:
        self.meeting_id = meeting_id
        super().__init__(f"Compass already exists for meeting: {meeting_id}")


class ActivityHasNoHouseholdError(Exception):

    def __init__(self, activity_id: UUID) -> None:
        self.activity_id = activity_id
        super().__init__(f"Activity has no household: {activity_id}")


def get_activity_with_household(db: Session, activity_id: UUID) -> Meeting:
    meeting = db.query(Meeting).filter(Meeting.meeting_id == activity_id).first()
    if meeting is None:
        raise ActivityNotFoundError(activity_id)
    return meeting


def compass_exists_for_meeting(db: Session, meeting_id: UUID) -> bool:
    return (
        db.query(CompassSnapshot)
        .filter(CompassSnapshot.meeting_id == meeting_id)
        .first()
        is not None
    )
