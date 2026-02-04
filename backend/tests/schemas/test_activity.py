from datetime import date

from src.schemas.activity import Activity, MeetingType


class TestMeetingType:

    def test_has_investment_value(self):
        assert MeetingType.INVESTMENT == "investment"

    def test_has_wealth_coaching_value(self):
        assert MeetingType.WEALTH_COACHING == "wealth_coaching"


class TestActivity:

    def test_has_required_fields(self):
        fields = Activity.model_fields.keys()
        assert "id" in fields
        assert "household_id" in fields
        assert "meeting_type" in fields
        assert "meeting_date" in fields
        assert "client_names" in fields

    def test_does_not_have_old_fields(self):
        fields = Activity.model_fields.keys()
        assert "activity_id" not in fields
        assert "activity_name" not in fields
        assert "activity_type" not in fields
        assert "is_active" not in fields

    def test_valid_activity_with_investment_type(self):
        activity = Activity(
            id="550e8400-e29b-41d4-a716-446655440000",
            household_id="660e8400-e29b-41d4-a716-446655440001",
            meeting_type=MeetingType.INVESTMENT,
            meeting_date=date(2024, 6, 15),
            client_names=["John Doe", "Jane Doe"],
        )
        assert activity.id == "550e8400-e29b-41d4-a716-446655440000"
        assert activity.household_id == "660e8400-e29b-41d4-a716-446655440001"
        assert activity.meeting_type == MeetingType.INVESTMENT
        assert activity.meeting_date == date(2024, 6, 15)
        assert activity.client_names == ["John Doe", "Jane Doe"]

    def test_valid_activity_with_wealth_coaching_type(self):
        activity = Activity(
            id="550e8400-e29b-41d4-a716-446655440000",
            household_id="660e8400-e29b-41d4-a716-446655440001",
            meeting_type=MeetingType.WEALTH_COACHING,
            meeting_date=date(2024, 7, 20),
            client_names=["Alice Smith"],
        )
        assert activity.meeting_type == MeetingType.WEALTH_COACHING

    def test_has_from_attributes_config(self):
        config = Activity.model_config
        assert config.get("from_attributes") is True

    def test_has_populate_by_name_config(self):
        config = Activity.model_config
        assert config.get("populate_by_name") is True

    def test_serializes_to_json_with_camel_case_aliases(self):
        activity = Activity(
            id="550e8400-e29b-41d4-a716-446655440000",
            household_id="660e8400-e29b-41d4-a716-446655440001",
            meeting_type=MeetingType.INVESTMENT,
            meeting_date=date(2024, 6, 15),
            client_names=["John Doe"],
        )
        json_output = activity.model_dump_json(by_alias=True)
        assert '"householdId"' in json_output
        assert '"meetingType"' in json_output
        assert '"meetingDate"' in json_output
        assert '"clientNames"' in json_output

    def test_serializes_meeting_type_as_string(self):
        activity = Activity(
            id="550e8400-e29b-41d4-a716-446655440000",
            household_id="660e8400-e29b-41d4-a716-446655440001",
            meeting_type=MeetingType.INVESTMENT,
            meeting_date=date(2024, 6, 15),
            client_names=["John Doe"],
        )
        json_output = activity.model_dump_json(by_alias=True)
        assert '"investment"' in json_output

    def test_empty_client_names_list(self):
        activity = Activity(
            id="550e8400-e29b-41d4-a716-446655440000",
            household_id="660e8400-e29b-41d4-a716-446655440001",
            meeting_type=MeetingType.INVESTMENT,
            meeting_date=date(2024, 6, 15),
            client_names=[],
        )
        assert activity.client_names == []
