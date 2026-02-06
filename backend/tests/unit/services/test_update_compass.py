"""Unit tests for the update compass service function."""

from datetime import date
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.households import Household
from src.db.models.external_data.meetings import Meeting
from src.services.compass import update_compass


def _create_draft_snapshot(
    db_session: Session,
    payload: dict | None = None,
    status: str = "draft",
) -> CompassSnapshot:
    """Insert a draft CompassSnapshot with required meeting and household."""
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


class TestUpdateCompassErrors:
    """Error cases for update_compass service."""

    def test_empty_payload_raises_value_error(self, db_session: Session) -> None:
        snapshot = _create_draft_snapshot(db_session)

        with pytest.raises(ValueError, match="No updateable sections provided"):
            update_compass(db_session, snapshot.report_id, {})
