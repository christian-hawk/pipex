"""Unit tests for the refresh_compass service function."""

from datetime import date
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.households import Household
from src.db.models.external_data.meetings import Meeting
from src.services.compass import (
    CompassFinalizedError,
    CompassNotFoundError,
    refresh_compass,
)


def _create_snapshot(
    db_session: Session,
    payload: dict | None = None,
    status: str = "draft",
) -> CompassSnapshot:
    """Insert a CompassSnapshot with required meeting and household."""
    household = Household(household_id=uuid4(), name="Test Household")
    db_session.add(household)
    db_session.flush()

    meeting = Meeting(
        meeting_id=uuid4(),
        household_id=household.household_id,
        meeting_type="investment",
        meeting_date=date(2025, 3, 15),
    )
    db_session.add(meeting)
    db_session.flush()

    snapshot = CompassSnapshot(
        report_id=uuid4(),
        meeting_id=meeting.meeting_id,
        trigger_type="manual",
        status=status,
        payload=payload or {},
    )
    db_session.add(snapshot)
    db_session.flush()
    return snapshot


class TestRefreshCompassNotFound:
    """Error path: refresh non-existent compass raises CompassNotFoundError."""

    def test_random_uuid_raises_not_found(self, db_session: Session) -> None:
        with pytest.raises(CompassNotFoundError):
            refresh_compass(db_session, uuid4())


class TestRefreshCompassFinalized:
    """Error path: refresh finalized compass raises CompassFinalizedError."""

    def test_finalized_compass_raises_error(self, db_session: Session) -> None:
        snapshot = _create_snapshot(db_session, status="finalized")
        with pytest.raises(CompassFinalizedError):
            refresh_compass(db_session, snapshot.report_id)
