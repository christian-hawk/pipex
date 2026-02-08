"""Unit tests for the update compass service function."""

from datetime import date
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.households import Household
from src.db.models.external_data.meetings import Meeting
from src.services.compass import CompassFinalizedError, CompassNotFoundError, update_compass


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


class TestUpdateCompassHappyPath:
    """Happy path for update_compass service."""

    def test_single_section_deep_merges_into_payload(
        self, db_session: Session
    ) -> None:
        initial_payload = {
            "meeting": {"id": "m1", "date": "2025-03-15", "teamNotes": "old notes"},
            "household": {"id": "h1", "clients": []},
        }
        snapshot = _create_draft_snapshot(db_session, payload=initial_payload)

        updated = update_compass(
            db_session, snapshot.report_id, {"meeting": {"teamNotes": "new notes"}}
        )

        assert updated.payload["meeting"]["teamNotes"] == "new notes"
        assert updated.payload["meeting"]["id"] == "m1"
        assert updated.payload["meeting"]["date"] == "2025-03-15"
        assert updated.payload["household"]["id"] == "h1"

    def test_multiple_sections_merges_all(self, db_session: Session) -> None:
        initial_payload = {
            "meeting": {"id": "m1", "teamNotes": "old"},
            "household": {"id": "h1", "financialGoals": "old goals"},
        }
        snapshot = _create_draft_snapshot(db_session, payload=initial_payload)

        updated = update_compass(
            db_session,
            snapshot.report_id,
            {
                "meeting": {"teamNotes": "updated"},
                "household": {"financialGoals": "new goals"},
            },
        )

        assert updated.payload["meeting"]["teamNotes"] == "updated"
        assert updated.payload["household"]["financialGoals"] == "new goals"
        assert updated.payload["meeting"]["id"] == "m1"
        assert updated.payload["household"]["id"] == "h1"

    def test_array_fields_replaced_entirely(self, db_session: Session) -> None:
        initial_payload = {
            "meetingAgenda": [
                {"topicNumber": 1, "title": "Old Topic"},
            ],
        }
        snapshot = _create_draft_snapshot(db_session, payload=initial_payload)

        new_agenda = [
            {"topicNumber": 1, "title": "New Topic"},
            {"topicNumber": 2, "title": "Added Topic"},
        ]
        updated = update_compass(
            db_session, snapshot.report_id, {"meetingAgenda": new_agenda}
        )

        assert updated.payload["meetingAgenda"] == new_agenda

    def test_updated_at_timestamp_refreshed(self, db_session: Session) -> None:
        snapshot = _create_draft_snapshot(db_session)
        original_updated_at = snapshot.updated_at

        updated = update_compass(
            db_session, snapshot.report_id, {"meeting": {"teamNotes": "edit"}}
        )

        assert updated.updated_at is not None
        assert updated.updated_at >= original_updated_at


class TestUpdateFinalizedCompass:
    """Finalized compass cannot be updated."""

    def test_finalized_compass_raises_error(self, db_session: Session) -> None:
        snapshot = _create_draft_snapshot(db_session, status="finalized")

        with pytest.raises(CompassFinalizedError):
            update_compass(
                db_session, snapshot.report_id, {"meeting": {"teamNotes": "edit"}}
            )


class TestUpdateNonExistentCompass:
    """Non-existent compass raises CompassNotFoundError."""

    def test_non_existent_compass_raises_error(self, db_session: Session) -> None:
        fake_id = uuid4()

        with pytest.raises(CompassNotFoundError):
            update_compass(
                db_session, fake_id, {"meeting": {"teamNotes": "edit"}}
            )
