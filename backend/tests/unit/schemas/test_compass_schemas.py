"""Unit tests for Compass Pydantic schemas."""

from uuid import uuid4

import pytest
from pydantic import ValidationError

from src.schemas.compass import CreateCompassRequest


class TestCreateCompassRequestErrors:

    def test_missing_activity_id(self) -> None:
        with pytest.raises(ValidationError):
            CreateCompassRequest.model_validate({})

    def test_null_activity_id(self) -> None:
        with pytest.raises(ValidationError):
            CreateCompassRequest.model_validate({"activityId": None})

    def test_invalid_uuid_string(self) -> None:
        with pytest.raises(ValidationError):
            CreateCompassRequest.model_validate({"activityId": "not-a-uuid"})

    def test_wrong_type_int(self) -> None:
        with pytest.raises(ValidationError):
            CreateCompassRequest.model_validate({"activityId": 12345})
