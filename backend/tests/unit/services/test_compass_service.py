"""Unit tests for Compass service business logic."""

from uuid import uuid4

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
