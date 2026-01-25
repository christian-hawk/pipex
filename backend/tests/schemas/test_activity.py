from src.schemas.activity import ActivityResponse


class TestActivityResponse:

    def test_has_required_fields(self):
        fields = ActivityResponse.model_fields.keys()
        assert "activity_id" in fields
        assert "activity_name" in fields
        assert "activity_type" in fields
        assert "is_active" in fields

    def test_valid_activity_response(self):
        activity = ActivityResponse(
            activity_id="550e8400-e29b-41d4-a716-446655440000",
            activity_name="Annual Review",
            activity_type="investment",
            is_active=True,
        )
        assert activity.activity_id == "550e8400-e29b-41d4-a716-446655440000"
        assert activity.activity_name == "Annual Review"
        assert activity.activity_type == "investment"
        assert activity.is_active is True

    def test_has_from_attributes_config(self):
        config = ActivityResponse.model_config
        assert config.get("from_attributes") is True

    def test_serializes_to_json(self):
        activity = ActivityResponse(
            activity_id="550e8400-e29b-41d4-a716-446655440000",
            activity_name="Wealth Coaching",
            activity_type="wealth_coaching",
            is_active=False,
        )
        json_output = activity.model_dump_json()
        assert "550e8400-e29b-41d4-a716-446655440000" in json_output
        assert "Wealth Coaching" in json_output
        assert "wealth_coaching" in json_output
