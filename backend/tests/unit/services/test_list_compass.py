"""Unit tests for the list compass reports service function."""

from datetime import date, datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.household_members import HouseholdMember
from src.db.models.external_data.households import Household
from src.db.models.external_data.meetings import Meeting
from src.db.models.external_data.persons import Person
from src.services.compass import list_compass_reports


def _create_snapshot(
    db_session: Session,
    household_name: str = "Test Household",
    meeting_date: date = date(2025, 3, 15),
    status: str = "draft",
    created_at: datetime | None = None,
    household_id: UUID | None = None,
) -> CompassSnapshot:
    """Helper to create a CompassSnapshot with required joined entities."""
    if household_id is None:
        household = Household(household_id=uuid4(), name=household_name)
        db_session.add(household)
        db_session.flush()
        household_id = household.household_id

    meeting = Meeting(
        meeting_id=uuid4(),
        household_id=household_id,
        meeting_type="investment",
        meeting_date=meeting_date,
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
    if created_at is not None:
        snapshot.created_at = created_at
    db_session.add(snapshot)
    db_session.flush()
    return snapshot


class TestListCompassReports:
    """US1: List all compass reports."""

    def test_returns_summaries_with_correct_fields(
        self, db_session: Session
    ) -> None:
        _create_snapshot(db_session)

        summaries, total = list_compass_reports(db_session, page=1, limit=20)

        assert total == 1
        summary = summaries[0]
        assert hasattr(summary, "id")
        assert hasattr(summary, "status")
        assert hasattr(summary, "meeting_date")
        assert hasattr(summary, "household_name")
        assert hasattr(summary, "created_at")

    def test_returns_empty_list_when_no_reports(
        self, db_session: Session
    ) -> None:
        summaries, total = list_compass_reports(db_session, page=1, limit=20)

        assert summaries == []
        assert total == 0

    def test_sorted_by_created_at_descending(
        self, db_session: Session
    ) -> None:
        older = datetime(2025, 1, 1, tzinfo=timezone.utc)
        newer = datetime(2025, 6, 1, tzinfo=timezone.utc)
        _create_snapshot(db_session, household_name="Older", created_at=older)
        _create_snapshot(db_session, household_name="Newer", created_at=newer)

        summaries, _ = list_compass_reports(db_session, page=1, limit=20)

        assert summaries[0].created_at > summaries[1].created_at

    def test_pagination_returns_correct_slice(
        self, db_session: Session
    ) -> None:
        for i in range(3):
            _create_snapshot(
                db_session,
                household_name=f"Household {i}",
                created_at=datetime(2025, 1, 1 + i, tzinfo=timezone.utc),
            )

        summaries, total = list_compass_reports(db_session, page=2, limit=1)

        assert len(summaries) == 1
        assert total == 3


class TestListCompassFilters:
    """US2+: Filter compass reports."""

    def test_filter_by_household_id(self, db_session: Session) -> None:
        household_a = Household(household_id=uuid4(), name="Household A")
        household_b = Household(household_id=uuid4(), name="Household B")
        db_session.add_all([household_a, household_b])
        db_session.flush()

        _create_snapshot(db_session, household_id=household_a.household_id)
        _create_snapshot(db_session, household_id=household_b.household_id)

        summaries, total = list_compass_reports(
            db_session, page=1, limit=20, household_id=household_a.household_id
        )

        assert total == 1
        assert summaries[0].household_name == "Household A"

    def test_filter_by_household_id_no_results(
        self, db_session: Session
    ) -> None:
        _create_snapshot(db_session)

        summaries, total = list_compass_reports(
            db_session, page=1, limit=20, household_id=uuid4()
        )

        assert summaries == []
        assert total == 0

    def test_filter_by_status_draft(self, db_session: Session) -> None:
        _create_snapshot(db_session, status="draft")
        _create_snapshot(db_session, status="finalized")

        summaries, total = list_compass_reports(
            db_session, page=1, limit=20, status="draft"
        )

        assert total == 1
        assert summaries[0].status == "draft"

    def test_filter_by_client_id(self, db_session: Session) -> None:
        household = Household(household_id=uuid4(), name="Client Household")
        db_session.add(household)
        db_session.flush()

        person = Person(
            person_id=uuid4(),
            first_name="Alice",
            last_name="Test",
            email="alice@test.com",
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

        _create_snapshot(db_session, household_id=household.household_id)
        _create_snapshot(db_session)  # different household

        summaries, total = list_compass_reports(
            db_session, page=1, limit=20, client_id=person.person_id
        )

        assert total == 1
        assert summaries[0].household_name == "Client Household"

    def test_filter_by_client_id_no_results(
        self, db_session: Session
    ) -> None:
        _create_snapshot(db_session)

        summaries, total = list_compass_reports(
            db_session, page=1, limit=20, client_id=uuid4()
        )

        assert summaries == []
        assert total == 0

    def test_combined_filters_use_and_logic(
        self, db_session: Session
    ) -> None:
        household = Household(household_id=uuid4(), name="Combined HH")
        db_session.add(household)
        db_session.flush()

        _create_snapshot(
            db_session, household_id=household.household_id, status="draft"
        )
        _create_snapshot(
            db_session, household_id=household.household_id, status="finalized"
        )
        _create_snapshot(db_session, status="draft")  # different household

        summaries, total = list_compass_reports(
            db_session,
            page=1,
            limit=20,
            household_id=household.household_id,
            status="draft",
        )

        assert total == 1
        assert summaries[0].household_name == "Combined HH"
        assert summaries[0].status == "draft"
