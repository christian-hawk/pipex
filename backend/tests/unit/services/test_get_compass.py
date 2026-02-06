"""Unit tests for GET compass service layer functions."""

from uuid import uuid4

import pytest

from src.db.models.compass.snapshots import CompassSnapshot
from src.services.compass import (
    CompassNotFoundError,
    build_compass_response,
    get_compass_by_id,
)


class TestGetCompassById:

    def test_returns_snapshot_when_exists(
        self, db_session, sample_meeting_with_household
    ) -> None:
        snapshot = CompassSnapshot(
            report_id=uuid4(),
            meeting_id=sample_meeting_with_household.meeting_id,
            trigger_type="manual",
            status="draft",
            payload={"meeting": {}, "household": {}},
        )
        db_session.add(snapshot)
        db_session.flush()

        result = get_compass_by_id(db_session, snapshot.report_id)
        assert result.report_id == snapshot.report_id

    def test_raises_not_found_when_missing(self, db_session) -> None:
        missing_id = uuid4()
        with pytest.raises(CompassNotFoundError) as exc_info:
            get_compass_by_id(db_session, missing_id)
        assert exc_info.value.report_id == missing_id


class TestCompassNotFoundError:

    def test_stores_report_id(self) -> None:
        report_id = uuid4()
        error = CompassNotFoundError(report_id)
        assert error.report_id == report_id
        assert str(report_id) in str(error)


class TestBuildCompassResponse:

    def test_full_response_includes_all_sections(
        self, db_session, sample_meeting_with_household
    ) -> None:
        snapshot = CompassSnapshot(
            report_id=uuid4(),
            meeting_id=sample_meeting_with_household.meeting_id,
            trigger_type="manual",
            status="draft",
            payload={
                "meeting": {"id": str(uuid4()), "date": "2025-03-15", "teamNotes": None},
                "household": {"id": str(uuid4()), "clients": [], "accounts": []},
                "lastMeetingRecap": {"whatTheyDid": [], "whatEvexiaDid": [], "documentsRequested": []},
                "meetingAgenda": [{"topicNumber": 1, "title": "Review"}],
            },
        )
        db_session.add(snapshot)
        db_session.flush()

        response = build_compass_response(snapshot)
        expected_keys = {
            "id", "status", "meeting", "household",
            "lastMeetingRecap", "meetingAgenda",
            "createdAt", "updatedAt", "finalizedAt",
        }
        assert expected_keys == set(response.keys())
