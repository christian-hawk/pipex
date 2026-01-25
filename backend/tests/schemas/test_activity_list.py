from src.schemas.activity import ActivityListResponse, ActivityResponse
from src.schemas.common import PaginationMeta


class TestActivityListResponse:

    def test_has_required_fields(self):
        fields = ActivityListResponse.model_fields.keys()
        assert "data" in fields
        assert "pagination" in fields

    def test_valid_activity_list_response(self):
        activity = ActivityResponse(
            activity_id="550e8400-e29b-41d4-a716-446655440000",
            activity_name="Annual Review",
            activity_type="investment",
            is_active=True,
        )
        pagination = PaginationMeta(
            total_items=1,
            page=1,
            page_size=20,
            total_pages=1,
        )
        response = ActivityListResponse(
            data=[activity],
            pagination=pagination,
        )
        assert len(response.data) == 1
        assert response.data[0].activity_name == "Annual Review"
        assert response.pagination.total_items == 1

    def test_has_from_attributes_config(self):
        config = ActivityListResponse.model_config
        assert config.get("from_attributes") is True

    def test_serializes_to_json(self):
        activity = ActivityResponse(
            activity_id="550e8400-e29b-41d4-a716-446655440000",
            activity_name="Wealth Coaching",
            activity_type="wealth_coaching",
            is_active=False,
        )
        pagination = PaginationMeta(
            total_items=100,
            page=5,
            page_size=20,
            total_pages=5,
        )
        response = ActivityListResponse(
            data=[activity],
            pagination=pagination,
        )
        json_output = response.model_dump_json()
        assert "Wealth Coaching" in json_output
        assert '"total_items":100' in json_output

    def test_empty_data_list(self):
        pagination = PaginationMeta(
            total_items=0,
            page=1,
            page_size=20,
            total_pages=0,
        )
        response = ActivityListResponse(
            data=[],
            pagination=pagination,
        )
        assert len(response.data) == 0
        assert response.pagination.total_items == 0
