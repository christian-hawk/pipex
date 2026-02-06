"""API tests for the GET /compass list endpoint."""

from datetime import date
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.household_members import HouseholdMember
from src.db.models.external_data.households import Household
from src.db.models.external_data.meetings import Meeting
from src.db.models.external_data.persons import Person


def _insert_compass_fixture(
    db_session: Session,
    household_name: str = "Smith Household",
    status: str = "draft",
    household_id: UUID | None = None,
) -> CompassSnapshot:
    """Insert a minimal CompassSnapshot with required Meeting and Household."""
    if household_id is None:
        household = Household(household_id=uuid4(), name=household_name)
        db_session.add(household)
        db_session.flush()
        household_id = household.household_id

    meeting = Meeting(
        meeting_id=uuid4(),
        household_id=household_id,
        meeting_type="investment",
        meeting_date=date(2025, 3, 15),
    )
    db_session.add(meeting)
    db_session.flush()

    snapshot = CompassSnapshot(
        report_id=uuid4(),
        meeting_id=meeting.meeting_id,
        trigger_type="manual",
        status=status,
        payload={},
    )
    db_session.add(snapshot)
    db_session.flush()
    return snapshot


class TestListCompassEndpoint:
    """US1: GET /compass returns paginated list."""

    def test_list_returns_200_with_correct_structure(
        self, client: TestClient, db_session: Session
    ) -> None:
        _insert_compass_fixture(db_session)

        response = client.get("/api/v1/compass")

        assert response.status_code == 200
        body = response.json()
        assert "data" in body
        assert "pagination" in body
        assert isinstance(body["data"], list)
        assert len(body["data"]) == 1

    def test_list_empty_returns_200_with_empty_data(
        self, client: TestClient
    ) -> None:
        response = client.get("/api/v1/compass")

        assert response.status_code == 200
        body = response.json()
        assert body["data"] == []
        assert body["pagination"]["total"] == 0

    def test_list_uses_camel_case_keys(
        self, client: TestClient, db_session: Session
    ) -> None:
        _insert_compass_fixture(db_session)

        response = client.get("/api/v1/compass")

        body = response.json()
        summary = body["data"][0]
        assert "meetingDate" in summary
        assert "householdName" in summary
        assert "createdAt" in summary
        pagination = body["pagination"]
        assert "totalPages" in pagination


class TestListCompassFiltersEndpoint:
    """US2+: GET /compass with filters."""

    def test_filter_by_household_id(
        self, client: TestClient, db_session: Session
    ) -> None:
        household_a = Household(household_id=uuid4(), name="Household A")
        household_b = Household(household_id=uuid4(), name="Household B")
        db_session.add_all([household_a, household_b])
        db_session.flush()

        _insert_compass_fixture(db_session, household_id=household_a.household_id)
        _insert_compass_fixture(db_session, household_id=household_b.household_id)

        response = client.get(
            f"/api/v1/compass?household_id={household_a.household_id}"
        )

        assert response.status_code == 200
        body = response.json()
        assert len(body["data"]) == 1
        assert body["data"][0]["householdName"] == "Household A"
        assert body["pagination"]["total"] == 1

    def test_filter_by_status(
        self, client: TestClient, db_session: Session
    ) -> None:
        _insert_compass_fixture(db_session, status="draft")
        _insert_compass_fixture(db_session, status="finalized")

        response = client.get("/api/v1/compass?status=draft")

        assert response.status_code == 200
        body = response.json()
        assert len(body["data"]) == 1
        assert body["data"][0]["status"] == "draft"

    def test_invalid_status_returns_422(self, client: TestClient) -> None:
        response = client.get("/api/v1/compass?status=invalid")

        assert response.status_code == 422

    def test_filter_by_client_id(
        self, client: TestClient, db_session: Session
    ) -> None:
        household = Household(household_id=uuid4(), name="Client HH")
        db_session.add(household)
        db_session.flush()

        person = Person(
            person_id=uuid4(),
            first_name="Bob",
            last_name="Test",
            email="bob@test.com",
        )
        db_session.add(person)
        db_session.flush()

        member = HouseholdMember(
            household_id=household.household_id,
            person_id=person.person_id,
            client_index=1,
        )
        db_session.add(member)
        db_session.flush()

        _insert_compass_fixture(db_session, household_id=household.household_id)
        _insert_compass_fixture(db_session)  # different household

        response = client.get(f"/api/v1/compass?client_id={person.person_id}")

        assert response.status_code == 200
        body = response.json()
        assert len(body["data"]) == 1
        assert body["data"][0]["householdName"] == "Client HH"

    def test_combined_filters(
        self, client: TestClient, db_session: Session
    ) -> None:
        household = Household(household_id=uuid4(), name="Combined HH")
        db_session.add(household)
        db_session.flush()

        _insert_compass_fixture(
            db_session, household_id=household.household_id, status="draft"
        )
        _insert_compass_fixture(
            db_session, household_id=household.household_id, status="finalized"
        )
        _insert_compass_fixture(db_session, status="draft")  # other household

        response = client.get(
            f"/api/v1/compass?household_id={household.household_id}&status=draft"
        )

        assert response.status_code == 200
        body = response.json()
        assert len(body["data"]) == 1
        assert body["data"][0]["householdName"] == "Combined HH"
        assert body["data"][0]["status"] == "draft"

    def test_page_exceeds_available_returns_empty_data(
        self, client: TestClient, db_session: Session
    ) -> None:
        _insert_compass_fixture(db_session)

        response = client.get("/api/v1/compass?page=999")

        assert response.status_code == 200
        body = response.json()
        assert body["data"] == []
        assert body["pagination"]["total"] == 1

    def test_invalid_uuid_household_returns_422(
        self, client: TestClient
    ) -> None:
        response = client.get("/api/v1/compass?household_id=not-a-uuid")

        assert response.status_code == 422

    def test_limit_exceeds_max_returns_422(
        self, client: TestClient
    ) -> None:
        response = client.get("/api/v1/compass?limit=101")

        assert response.status_code == 422
