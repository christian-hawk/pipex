"""Unit tests for Compass Pydantic schemas."""

from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from src.schemas.compass import CreateCompassRequest


class TestCreateCompassRequestErrors:

    def test_missing_activity_id_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError) as exc_info:
            CreateCompassRequest()

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("activityId",) for error in errors)

    def test_null_activity_id_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError) as exc_info:
            CreateCompassRequest(activityId=None)

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("activityId",) for error in errors)

    def test_invalid_uuid_string_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError) as exc_info:
            CreateCompassRequest(activityId="not-a-valid-uuid")

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("activityId",) for error in errors)

    def test_wrong_type_int_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError) as exc_info:
            CreateCompassRequest(activityId=12345)

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("activityId",) for error in errors)
