"""Test configuration and fixtures."""

from collections.abc import Generator
from datetime import date
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from src.config import secrets
from src.db.base import Base
from src.db import models  # noqa: F401 - Import to register models with Base

engine = create_engine(secrets.database_url)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    """Create a database session with transaction rollback for test isolation."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Create a test client with database session override."""
    from src.db.session import get_db
    from src.main import app

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_household(db_session: Session):
    """Create a sample household for testing."""
    from src.db.models.external_data.households import Household

    household = Household(
        household_id=uuid4(),
        name="Test Household",
    )
    db_session.add(household)
    db_session.flush()
    return household


@pytest.fixture
def sample_persons(db_session: Session) -> list:
    """Create sample persons for testing."""
    from src.db.models.external_data.persons import Person

    persons = [
        Person(
            person_id=uuid4(),
            first_name="John",
            last_name="Smith",
            email="john.smith@example.com",
        ),
        Person(
            person_id=uuid4(),
            first_name="Jane",
            last_name="Smith",
            email="jane.smith@example.com",
        ),
    ]
    for person in persons:
        db_session.add(person)
    db_session.flush()
    return persons


@pytest.fixture
def sample_meetings(
    db_session: Session,
    sample_household,
    sample_persons: list,
) -> list:
    """Create sample meetings with participants for testing."""
    from src.db.models.external_data.meetings import Meeting
    from src.db.models.external_data.meeting_participants import MeetingParticipant

    meetings = [
        Meeting(
            meeting_id=uuid4(),
            household_id=sample_household.household_id,
            meeting_type="investment",
            meeting_date=date(2025, 3, 15),
        ),
        Meeting(
            meeting_id=uuid4(),
            household_id=sample_household.household_id,
            meeting_type="wealth_coaching",
            meeting_date=date(2025, 3, 10),
        ),
        Meeting(
            meeting_id=uuid4(),
            household_id=sample_household.household_id,
            meeting_type="investment",
            meeting_date=date(2025, 3, 20),
        ),
    ]
    for meeting in meetings:
        db_session.add(meeting)

    db_session.flush()

    for meeting in meetings:
        for person in sample_persons:
            participant = MeetingParticipant(
                meeting_id=meeting.meeting_id,
                person_id=person.person_id,
            )
            db_session.add(participant)

    db_session.flush()
    return meetings


@pytest.fixture
def sample_meetings_for_pagination(
    db_session: Session,
    sample_household,
    sample_persons: list,
) -> list:
    """Create 5 meetings for pagination testing."""
    from src.db.models.external_data.meetings import Meeting
    from src.db.models.external_data.meeting_participants import MeetingParticipant

    meetings = [
        Meeting(
            meeting_id=uuid4(),
            household_id=sample_household.household_id,
            meeting_type="investment",
            meeting_date=date(2025, 3, 1 + i),
        )
        for i in range(5)
    ]
    for meeting in meetings:
        db_session.add(meeting)

    db_session.flush()

    for meeting in meetings:
        participant = MeetingParticipant(
            meeting_id=meeting.meeting_id,
            person_id=sample_persons[0].person_id,
        )
        db_session.add(participant)

    db_session.flush()
    return meetings


@pytest.fixture
def sample_household_with_members(db_session: Session, sample_persons: list):
    """Create a household with members for testing households endpoint."""
    from decimal import Decimal

    from src.db.models.external_data.household_members import HouseholdMember
    from src.db.models.external_data.households import Household

    household = Household(
        household_id=uuid4(),
        name="Smith Family",
        net_worth=Decimal("1500000.00"),
    )
    db_session.add(household)
    db_session.flush()

    for idx, person in enumerate(sample_persons):
        member = HouseholdMember(
            household_id=household.household_id,
            person_id=person.person_id,
            client_index=idx + 1,
        )
        db_session.add(member)

    db_session.flush()
    return household


@pytest.fixture
def sample_households_for_sorting(db_session: Session) -> list:
    """Create multiple households for sorting tests."""
    from decimal import Decimal

    from src.db.models.external_data.households import Household

    households = [
        Household(household_id=uuid4(), name="Zeta Household", net_worth=Decimal("500000.00")),
        Household(household_id=uuid4(), name="Alpha Household", net_worth=Decimal("1000000.00")),
        Household(household_id=uuid4(), name="Beta Household", net_worth=None),
    ]
    for h in households:
        db_session.add(h)
    db_session.flush()
    return households


@pytest.fixture
def sample_households_for_pagination(db_session: Session) -> list:
    """Create 5 households for pagination testing."""
    from decimal import Decimal

    from src.db.models.external_data.households import Household

    households = [
        Household(household_id=uuid4(), name=f"Household {chr(65 + i)}", net_worth=Decimal(f"{(i + 1) * 100000}.00"))
        for i in range(5)
    ]
    for h in households:
        db_session.add(h)
    db_session.flush()
    return households


@pytest.fixture
def sample_meeting_with_household(db_session: Session, sample_household):
    """Create a single meeting linked to a household for compass tests."""
    from src.db.models.external_data.meetings import Meeting

    meeting = Meeting(
        meeting_id=uuid4(),
        household_id=sample_household.household_id,
        meeting_type="investment",
        meeting_date=date(2025, 3, 15),
    )
    db_session.add(meeting)
    db_session.flush()
    return meeting


@pytest.fixture
def compass_full_fixture(db_session: Session):
    """Create a complete set of data for compass payload assembly tests."""
    from decimal import Decimal

    from src.db.models.app.household_documents import HouseholdDocument
    from src.db.models.app.household_planning import HouseholdPlanning
    from src.db.models.external_data.accounts import Account
    from src.db.models.external_data.household_members import HouseholdMember
    from src.db.models.external_data.households import Household
    from src.db.models.external_data.meetings import Meeting
    from src.db.models.external_data.persons import Person

    household = Household(
        household_id=uuid4(),
        name="Smith Family",
        net_worth=Decimal("1500000.00"),
        primary_residence_value=Decimal("500000.00"),
        risk_tolerance="balanced",
    )
    db_session.add(household)
    db_session.flush()

    person_one = Person(
        person_id=uuid4(),
        first_name="John",
        last_name="Smith",
        dob=date(1970, 5, 20),
        email="john@example.com",
        vulnerability_flag=False,
        tax_sensitive_udf=True,
    )
    person_two = Person(
        person_id=uuid4(),
        first_name="Jane",
        last_name="Smith",
        dob=date(1972, 8, 10),
        email="jane@example.com",
        vulnerability_flag=False,
        tax_sensitive_udf=False,
    )
    db_session.add_all([person_one, person_two])
    db_session.flush()

    db_session.add_all([
        HouseholdMember(
            household_id=household.household_id,
            person_id=person_one.person_id,
            client_index=1,
        ),
        HouseholdMember(
            household_id=household.household_id,
            person_id=person_two.person_id,
            client_index=2,
        ),
    ])
    db_session.flush()

    account = Account(
        account_id=uuid4(),
        household_id=household.household_id,
        owner_id=person_one.person_id,
        name="Joint Investment",
        balance=Decimal("750000.00"),
        cumulative_distributions=Decimal("25000.00"),
    )
    db_session.add(account)
    db_session.flush()

    planning = HouseholdPlanning(
        household_id=household.household_id,
        income_years=12,
        withdrawal_rate=Decimal("4.20"),
        financial_goals="Retire at 65",
        income_need_travel=Decimal("25000.00"),
        other_goals_notes="Fund grandchildren education",
        income_explanation="Current allocation supports 12 years",
        wealth_coach_notes="Consider rebalancing toward income",
        comfort_spectrum_on_file=True,
    )
    db_session.add(planning)
    db_session.flush()

    document = HouseholdDocument(
        document_id=uuid4(),
        household_id=household.household_id,
        name="Income Projection Report",
        doc_type="pdf",
        uri="https://docs.evexia.com/reports/income-2025",
    )
    db_session.add(document)
    db_session.flush()

    meeting = Meeting(
        meeting_id=uuid4(),
        household_id=household.household_id,
        meeting_type="investment",
        meeting_date=date(2025, 3, 15),
        team_notes="Review portfolio allocation",
    )
    db_session.add(meeting)
    db_session.flush()

    return {
        "household": household,
        "persons": [person_one, person_two],
        "account": account,
        "planning": planning,
        "document": document,
        "meeting": meeting,
    }
