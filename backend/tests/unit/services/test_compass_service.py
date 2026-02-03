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
