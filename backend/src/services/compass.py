"""Compass business logic for creating and managing compass reports."""

import logging
from uuid import UUID

from sqlalchemy.orm import Session

from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.meetings import Meeting
from src.schemas.compass import DataFetchResult
from src.services.data_fetcher import DataFetcherService

logger = logging.getLogger(__name__)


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


async def invoke_data_fetcher(
    fetcher: DataFetcherService, activity_id: UUID
) -> DataFetchResult:
    try:
        result = await fetcher.fetch_data_for_activity(activity_id)
    except Exception:
        logger.warning("Data fetcher failed for activity %s", activity_id)
        return DataFetchResult(
            status="failed", activity_id=activity_id, errors=["Data fetch failed"]
        )
    if result.status == "failed":
        logger.warning(
            "Data fetcher returned failure for activity %s: %s",
            activity_id,
            result.errors,
        )
    return result


def compass_exists_for_meeting(db: Session, meeting_id: UUID) -> bool:
    return (
        db.query(CompassSnapshot)
        .filter(CompassSnapshot.meeting_id == meeting_id)
        .first()
        is not None
    )
