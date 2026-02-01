from datetime import date

from src.schemas.activity import Activity, ActivityListResponse, MeetingType
from src.schemas.common import PaginationMeta


class TestActivityListResponse:

    def test_has_required_fields(self):
        fields = ActivityListResponse.model_fields.keys()
        assert "data" in fields
        assert "pagination" in fields

    def test_valid_activity_list_response(self):
        activity = Activity(
            id="550e8400-e29b-41d4-a716-446655440000",
            household_id="660e8400-e29b-41d4-a716-446655440001",
            meeting_type=MeetingType.INVESTMENT,
            meeting_date=date(2024, 6, 15),
            client_names=["John Doe", "Jane Doe"],
        )
        pagination = PaginationMeta(
            total=1,
            page=1,
            limit=20,
            total_pages=1,
        )
        response = ActivityListResponse(
            data=[activity],
            pagination=pagination,
        )
        assert len(response.data) == 1
        assert response.data[0].meeting_type == MeetingType.INVESTMENT
        assert response.pagination.total == 1

    def test_has_from_attributes_config(self):
        config = ActivityListResponse.model_config
        assert config.get("from_attributes") is True

    def test_serializes_to_json_with_camel_case(self):
        activity = Activity(
            id="550e8400-e29b-41d4-a716-446655440000",
            household_id="660e8400-e29b-41d4-a716-446655440001",
            meeting_type=MeetingType.WEALTH_COACHING,
            meeting_date=date(2024, 7, 20),
            client_names=["Alice Smith"],
        )
        pagination = PaginationMeta(
            total=100,
            page=5,
            limit=20,
            total_pages=5,
        )
        response = ActivityListResponse(
            data=[activity],
            pagination=pagination,
        )
        json_output = response.model_dump_json(by_alias=True)
        assert '"householdId"' in json_output
        assert '"meetingType"' in json_output
        assert '"meetingDate"' in json_output
        assert '"clientNames"' in json_output
        assert '"wealth_coaching"' in json_output
        assert '"total":100' in json_output

    def test_empty_data_list(self):
        pagination = PaginationMeta(
            total=0,
            page=1,
            limit=20,
            total_pages=0,
        )
        response = ActivityListResponse(
            data=[],
            pagination=pagination,
        )
        assert len(response.data) == 0
        assert response.pagination.total == 0

    def test_multiple_activities(self):
        activity_one = Activity(
            id="550e8400-e29b-41d4-a716-446655440000",
            household_id="660e8400-e29b-41d4-a716-446655440001",
            meeting_type=MeetingType.INVESTMENT,
            meeting_date=date(2024, 6, 15),
            client_names=["John Doe"],
        )
        activity_two = Activity(
            id="550e8400-e29b-41d4-a716-446655440002",
            household_id="660e8400-e29b-41d4-a716-446655440003",
            meeting_type=MeetingType.WEALTH_COACHING,
            meeting_date=date(2024, 7, 20),
            client_names=["Jane Smith", "Bob Smith"],
        )
        pagination = PaginationMeta(
            total=2,
            page=1,
            limit=20,
            total_pages=1,
        )
        response = ActivityListResponse(
            data=[activity_one, activity_two],
            pagination=pagination,
        )
        assert len(response.data) == 2
        assert response.data[0].meeting_type == MeetingType.INVESTMENT
        assert response.data[1].meeting_type == MeetingType.WEALTH_COACHING
