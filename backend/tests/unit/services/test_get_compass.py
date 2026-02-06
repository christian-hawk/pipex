"""Unit tests for GET compass service layer functions."""

from uuid import uuid4

import pytest

from src.db.models.compass.snapshots import CompassSnapshot
from src.services.compass import (
    CompassNotFoundError,
    build_compass_response,
    filter_payload_sections,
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

    def test_null_sections_in_payload_returned_as_null(
        self, db_session, sample_meeting_with_household
    ) -> None:
        snapshot = CompassSnapshot(
            report_id=uuid4(),
            meeting_id=sample_meeting_with_household.meeting_id,
            trigger_type="manual",
            status="draft",
            payload={
                "meeting": None,
                "household": {"id": "h1", "clients": [], "accounts": []},
            },
        )
        db_session.add(snapshot)
        db_session.flush()

        response = build_compass_response(snapshot)
        assert response["meeting"] is None
        assert response["household"]["accounts"] == []
        assert response["meetingAgenda"] == []
        assert response["lastMeetingRecap"] is None


SAMPLE_PAYLOAD = {
    "meeting": {"id": "m1", "date": "2025-03-15", "teamNotes": None},
    "household": {
        "id": "h1",
        "clients": [{"id": "c1", "firstName": "Alice"}],
        "accounts": [{"id": "a1", "name": "IRA"}],
        "estatePlan": {"hasPlan": True},
        "incomeDepartment": {"desiredIncomeYears": 25},
    },
    "lastMeetingRecap": {"whatTheyDid": ["item1"]},
    "meetingAgenda": [{"topicNumber": 1, "title": "Review"}],
}


class TestFilterPayloadSections:

    def test_returns_full_payload_when_sections_is_none(self) -> None:
        result = filter_payload_sections(SAMPLE_PAYLOAD, None)
        assert set(result.keys()) == set(SAMPLE_PAYLOAD.keys())

    def test_filters_top_level_section(self) -> None:
        result = filter_payload_sections(SAMPLE_PAYLOAD, ["meeting"])
        assert "meeting" in result
        assert "household" not in result
        assert "meetingAgenda" not in result

    def test_sub_household_section_nested_in_wrapper(self) -> None:
        result = filter_payload_sections(SAMPLE_PAYLOAD, ["clients"])
        assert "household" in result
        assert "clients" in result["household"]
        assert "accounts" not in result["household"]
        assert "meeting" not in result

    def test_multiple_sub_household_sections_merged(self) -> None:
        result = filter_payload_sections(SAMPLE_PAYLOAD, ["clients", "accounts"])
        assert "household" in result
        assert "clients" in result["household"]
        assert "accounts" in result["household"]
        assert "estatePlan" not in result["household"]

    def test_household_section_returns_full_household(self) -> None:
        result = filter_payload_sections(SAMPLE_PAYLOAD, ["household"])
        assert result["household"] == SAMPLE_PAYLOAD["household"]

    def test_empty_sections_list_returns_full_payload(self) -> None:
        result = filter_payload_sections(SAMPLE_PAYLOAD, [])
        assert set(result.keys()) == set(SAMPLE_PAYLOAD.keys())
