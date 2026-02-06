"""Unit tests for Compass Pydantic schemas."""

from uuid import uuid4

import pytest
from pydantic import ValidationError

from src.schemas.compass import CreateCompassRequest, DataFetchResult


class TestCreateCompassRequestErrors:

    def test_missing_activity_id(self) -> None:
        with pytest.raises(ValidationError):
            CreateCompassRequest.model_validate({})

    def test_null_activity_id(self) -> None:
        with pytest.raises(ValidationError):
            CreateCompassRequest.model_validate({"activityId": None})

    def test_invalid_uuid_string(self) -> None:
        # activity_id is now a string field, so any string is valid
        request = CreateCompassRequest.model_validate({"activityId": "not-a-uuid"})
        assert request.activity_id == "not-a-uuid"

    def test_wrong_type_int(self) -> None:
        with pytest.raises(ValidationError):
            CreateCompassRequest.model_validate({"activityId": 12345})


class TestCreateCompassRequestHappyPath:

    def test_valid_uuid_string_accepted(self) -> None:
        request = CreateCompassRequest.model_validate({"activityId": "550e8400-e29b-41d4-a716-446655440000"})
        assert str(request.activity_id) == "550e8400-e29b-41d4-a716-446655440000"

    def test_valid_uuid_object_accepted(self) -> None:
        test_uuid = uuid4()
        request = CreateCompassRequest.model_validate({"activityId": str(test_uuid)})
        assert request.activity_id == str(test_uuid)

    def test_extra_fields_ignored(self) -> None:
        test_uuid = uuid4()
        request = CreateCompassRequest.model_validate({"activityId": str(test_uuid), "extra": "ignored"})
        assert request.activity_id == str(test_uuid)


class TestDataFetchResultErrors:

    def test_invalid_status_value(self) -> None:
        with pytest.raises(ValidationError):
            DataFetchResult.model_validate({"status": "invalid"})

    def test_missing_status(self) -> None:
        with pytest.raises(ValidationError):
            DataFetchResult.model_validate({})

    def test_negative_entities_created(self) -> None:
        with pytest.raises(ValidationError):
            DataFetchResult.model_validate({"status": "success", "entities_created": -1})


class TestDataFetchResultHappyPath:

    def test_success_status_with_entities(self) -> None:
        result = DataFetchResult.model_validate({"status": "success", "entities_created": 5})
        assert result.status == "success"
        assert result.entities_created == 5

    def test_failed_status_with_errors(self) -> None:
        result = DataFetchResult.model_validate({"status": "failed", "entities_created": 0, "errors": ["timeout"]})
        assert result.status == "failed"
        assert result.errors == ["timeout"]

    def test_defaults(self) -> None:
        result = DataFetchResult.model_validate({"status": "success"})
        assert result.entities_created == 0
        assert result.errors == []


class TestCompassResponseSerialization:

    def test_full_compass_schema_serializes_correctly(self) -> None:
        from src.schemas.compass import CompassResponse

        data = {
            "id": str(uuid4()),
            "status": "draft",
            "meeting": {
                "id": str(uuid4()),
                "date": "2025-03-15",
                "teamNotes": "Review portfolio",
            },
            "household": {
                "id": str(uuid4()),
                "clients": [],
            },
            "createdAt": "2025-03-15T10:00:00Z",
            "updatedAt": "2025-03-15T10:00:00Z",
        }
        response = CompassResponse.model_validate(data)
        assert response.status == "draft"
        assert response.meeting is not None
        assert response.household is not None

    def test_camel_case_aliases_work(self) -> None:
        from src.schemas.compass import CompassResponse

        compass_id = str(uuid4())
        meeting_id = str(uuid4())
        household_id = str(uuid4())
        data = {
            "id": compass_id,
            "status": "draft",
            "meeting": {
                "id": meeting_id,
                "date": "2025-03-15",
                "teamNotes": "Notes here",
            },
            "household": {
                "id": household_id,
                "clients": [],
            },
            "createdAt": "2025-03-15T10:00:00Z",
            "updatedAt": "2025-03-15T10:00:00Z",
            "finalizedAt": None,
        }
        response = CompassResponse.model_validate(data)
        serialized = response.model_dump(by_alias=True)
        assert "createdAt" in serialized
        assert "updatedAt" in serialized
        assert serialized["meeting"]["teamNotes"] == "Notes here"


class TestClientResponseSchemaErrors:

    def test_client_without_date_of_birth_raises_validation_error(self) -> None:
        from src.schemas.compass import ClientResponse

        with pytest.raises(ValidationError):
            ClientResponse.model_validate({
                "id": str(uuid4()),
                "firstName": "John",
                "lastName": "Smith",
            })

    def test_account_with_negative_balance_raises_validation_error(self) -> None:
        from src.schemas.compass import AccountResponse

        with pytest.raises(ValidationError):
            AccountResponse.model_validate({
                "id": str(uuid4()),
                "name": "Checking",
                "balance": -100.0,
            })
