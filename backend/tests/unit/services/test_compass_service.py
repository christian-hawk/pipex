"""Unit tests for Compass service business logic."""

from uuid import uuid4

import pytest

from src.services.compass import (
    ActivityHasNoHouseholdError,
    ActivityNotFoundError,
    CompassAlreadyExistsError,
)


class TestCompassExceptions:

    def test_activity_not_found_stores_activity_id(self) -> None:
        activity_id = uuid4()
        error = ActivityNotFoundError(activity_id)
        assert error.activity_id == activity_id

    def test_activity_not_found_has_descriptive_message(self) -> None:
        activity_id = uuid4()
        error = ActivityNotFoundError(activity_id)
        assert str(activity_id) in str(error)

    def test_compass_already_exists_stores_meeting_id(self) -> None:
        meeting_id = uuid4()
        error = CompassAlreadyExistsError(meeting_id)
        assert error.meeting_id == meeting_id

    def test_activity_has_no_household_stores_activity_id(self) -> None:
        activity_id = uuid4()
        error = ActivityHasNoHouseholdError(activity_id)
        assert error.activity_id == activity_id


class TestGetActivityWithHousehold:

    def test_raises_activity_not_found_when_missing(self, db_session) -> None:
        from src.services.compass import get_activity_with_household

        nonexistent_id = uuid4()
        with pytest.raises(ActivityNotFoundError) as exc_info:
            get_activity_with_household(db_session, nonexistent_id)
        assert exc_info.value.activity_id == nonexistent_id

    def test_returns_meeting_with_valid_household(
        self, db_session, sample_meeting_with_household
    ) -> None:
        from src.services.compass import get_activity_with_household

        meeting = get_activity_with_household(
            db_session, sample_meeting_with_household.meeting_id
        )
        assert meeting.meeting_id == sample_meeting_with_household.meeting_id
        assert meeting.household_id is not None


class TestCompassExistsForMeeting:

    def test_returns_true_when_compass_exists(
        self, db_session, sample_meeting_with_household
    ) -> None:
        from src.services.compass import compass_exists_for_meeting

        from src.db.models.compass.snapshots import CompassSnapshot

        snapshot = CompassSnapshot(
            report_id=uuid4(),
            meeting_id=sample_meeting_with_household.meeting_id,
            trigger_type="manual",
            status="draft",
            payload={},
        )
        db_session.add(snapshot)
        db_session.flush()

        assert compass_exists_for_meeting(
            db_session, sample_meeting_with_household.meeting_id
        ) is True

    def test_returns_false_when_no_compass(self, db_session) -> None:
        from src.services.compass import compass_exists_for_meeting

        assert compass_exists_for_meeting(db_session, uuid4()) is False


class TestInvokeDataFetcherErrors:

    @pytest.mark.asyncio
    async def test_failure_logs_warning(self, caplog) -> None:
        import logging

        from src.services.compass import invoke_data_fetcher
        from src.services.data_fetcher import MockDataFetcher

        fetcher = MockDataFetcher(simulate_failure=True)
        with caplog.at_level(logging.WARNING, logger="src.services.compass"):
            await invoke_data_fetcher(fetcher, uuid4())
        assert any("fail" in r.message.lower() for r in caplog.records)

    @pytest.mark.asyncio
    async def test_failure_still_returns_result(self) -> None:
        from src.services.compass import invoke_data_fetcher
        from src.services.data_fetcher import MockDataFetcher

        fetcher = MockDataFetcher(simulate_failure=True)
        result = await invoke_data_fetcher(fetcher, uuid4())
        assert result is not None
        assert result.status == "failed"


class TestAssembleCompassPayloadErrors:

    def test_missing_household_data_returns_null_fields(
        self, db_session, sample_meeting_with_household
    ) -> None:
        from src.services.compass import assemble_compass_payload

        payload = assemble_compass_payload(
            db_session, sample_meeting_with_household
        )
        assert payload["household"]["netWorth"] is None

    def test_missing_clients_returns_empty_array(self, db_session) -> None:
        from datetime import date

        from src.db.models.external_data.households import Household
        from src.db.models.external_data.meetings import Meeting
        from src.services.compass import assemble_compass_payload

        household = Household(household_id=uuid4(), name="Empty Household")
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

        payload = assemble_compass_payload(db_session, meeting)
        assert payload["household"]["clients"] == []

    def test_missing_accounts_returns_empty_array(
        self, db_session, sample_meeting_with_household
    ) -> None:
        from src.services.compass import assemble_compass_payload

        payload = assemble_compass_payload(
            db_session, sample_meeting_with_household
        )
        assert payload["household"]["accounts"] == []


class TestCreateCompassErrors:

    def test_db_error_raises_exception(
        self, db_session, sample_meeting_with_household
    ) -> None:
        from unittest.mock import patch

        from src.services.compass import create_compass

        with patch.object(db_session, "flush", side_effect=Exception("db error")):
            with pytest.raises(Exception, match="db error"):
                create_compass(
                    db=db_session,
                    meeting=sample_meeting_with_household,
                    created_by=uuid4(),
                )


class TestCreateCompassHappyPath:

    def test_create_compass_returns_snapshot(
        self, db_session, compass_full_fixture
    ) -> None:
        from src.db.models.compass.snapshots import CompassSnapshot
        from src.services.compass import create_compass

        meeting = compass_full_fixture["meeting"]
        result = create_compass(db=db_session, meeting=meeting)
        assert isinstance(result, CompassSnapshot)

    def test_compass_has_status_draft(
        self, db_session, compass_full_fixture
    ) -> None:
        from src.services.compass import create_compass

        meeting = compass_full_fixture["meeting"]
        result = create_compass(db=db_session, meeting=meeting)
        assert result.status == "draft"

    def test_compass_has_trigger_type_manual(
        self, db_session, compass_full_fixture
    ) -> None:
        from src.services.compass import create_compass

        meeting = compass_full_fixture["meeting"]
        result = create_compass(db=db_session, meeting=meeting)
        assert result.trigger_type == "manual"

    def test_compass_has_created_by_from_param(
        self, db_session, compass_full_fixture
    ) -> None:
        from src.db.models.auth.users import User
        from src.services.compass import create_compass

        user = User(user_id=uuid4(), email="advisor@evexia.com")
        db_session.add(user)
        db_session.flush()

        meeting = compass_full_fixture["meeting"]
        result = create_compass(
            db=db_session, meeting=meeting, created_by=user.user_id
        )
        assert result.created_by == user.user_id


class TestAssembleCompassPayloadHappyPath:

    def test_payload_contains_meeting_section(
        self, db_session, compass_full_fixture
    ) -> None:
        from src.services.compass import assemble_compass_payload

        meeting = compass_full_fixture["meeting"]
        payload = assemble_compass_payload(db_session, meeting)
        assert "meeting" in payload
        assert payload["meeting"]["id"] == str(meeting.meeting_id)
        assert payload["meeting"]["date"] == str(meeting.meeting_date)

    def test_payload_contains_household_section(
        self, db_session, compass_full_fixture
    ) -> None:
        from src.services.compass import assemble_compass_payload

        meeting = compass_full_fixture["meeting"]
        payload = assemble_compass_payload(db_session, meeting)
        assert "household" in payload
        household_id = str(compass_full_fixture["household"].household_id)
        assert payload["household"]["id"] == household_id

    def test_payload_contains_clients_array(
        self, db_session, compass_full_fixture
    ) -> None:
        from src.services.compass import assemble_compass_payload

        meeting = compass_full_fixture["meeting"]
        payload = assemble_compass_payload(db_session, meeting)
        assert len(payload["household"]["clients"]) == 2

    def test_payload_contains_accounts_array(
        self, db_session, compass_full_fixture
    ) -> None:
        from src.services.compass import assemble_compass_payload

        meeting = compass_full_fixture["meeting"]
        payload = assemble_compass_payload(db_session, meeting)
        assert len(payload["household"]["accounts"]) == 1
        assert payload["household"]["accounts"][0]["name"] == "Joint Investment"

    def test_payload_contains_estate_plan_section(
        self, db_session, compass_full_fixture
    ) -> None:
        from src.services.compass import assemble_compass_payload

        meeting = compass_full_fixture["meeting"]
        payload = assemble_compass_payload(db_session, meeting)
        assert "estatePlan" in payload["household"]

    def test_payload_contains_income_department_section(
        self, db_session, compass_full_fixture
    ) -> None:
        from src.services.compass import assemble_compass_payload

        meeting = compass_full_fixture["meeting"]
        payload = assemble_compass_payload(db_session, meeting)
        assert "incomeDepartment" in payload["household"]
