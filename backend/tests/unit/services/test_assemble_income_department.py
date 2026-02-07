"""Unit tests for _assemble_income_department_payload with expanded fields."""

from decimal import Decimal
from uuid import uuid4

from sqlalchemy.orm import Session

from src.db.models.app.household_documents import HouseholdDocument
from src.db.models.app.household_planning import HouseholdPlanning
from src.db.models.external_data.households import Household
from src.services.compass import _assemble_income_department_payload


def _create_household(db_session: Session) -> Household:
    household = Household(household_id=uuid4(), name="Test Household")
    db_session.add(household)
    db_session.flush()
    return household


class TestAssembleWithoutPlanning:
    """When no HouseholdPlanning row exists."""

    def test_no_planning_no_docs_returns_empty(self, db_session: Session) -> None:
        household = _create_household(db_session)
        result = _assemble_income_department_payload(db_session, household.household_id)
        assert result == {}

    def test_no_planning_with_docs_returns_docs_only(
        self, db_session: Session
    ) -> None:
        household = _create_household(db_session)
        doc = HouseholdDocument(
            document_id=uuid4(),
            household_id=household.household_id,
            name="Report",
            doc_type="pdf",
            uri="https://example.com/r",
        )
        db_session.add(doc)
        db_session.flush()

        result = _assemble_income_department_payload(db_session, household.household_id)
        assert result == {
            "referencedDocuments": [
                {"name": "Report", "type": "pdf", "uri": "https://example.com/r"}
            ],
        }


class TestAssembleWithFullPlanning:
    """When HouseholdPlanning has all fields populated."""

    def test_all_fields_assembled(
        self, db_session: Session, compass_full_fixture: dict
    ) -> None:
        household = compass_full_fixture["household"]
        result = _assemble_income_department_payload(
            db_session, household.household_id
        )

        assert result["desiredIncomeYears"] == 12
        assert result["withdrawalRate10YearPercentage"] == 4.2
        assert result["financialGoals"] == "Retire at 65"
        assert result["incomeNeedTravel"] == 25000.0
        assert result["otherGoalsAndNotes"] == "Fund grandchildren education"
        assert result["explanation"] == "Current allocation supports 12 years"
        assert result["wealthCoachNotes"] == "Consider rebalancing toward income"
        assert result["comfortSpectrum"] == {"isOnFile": True}

    def test_documents_included(
        self, db_session: Session, compass_full_fixture: dict
    ) -> None:
        household = compass_full_fixture["household"]
        result = _assemble_income_department_payload(
            db_session, household.household_id
        )
        assert len(result["referencedDocuments"]) == 1
        assert result["referencedDocuments"][0]["name"] == "Income Projection Report"
        assert result["referencedDocuments"][0]["type"] == "pdf"

    def test_income_need_travel_decimal_to_float(
        self, db_session: Session, compass_full_fixture: dict
    ) -> None:
        household = compass_full_fixture["household"]
        result = _assemble_income_department_payload(
            db_session, household.household_id
        )
        assert isinstance(result["incomeNeedTravel"], float)


class TestAssembleWithPartialPlanning:
    """When HouseholdPlanning has only some fields."""

    def test_null_fields_returned_as_none(self, db_session: Session) -> None:
        household = _create_household(db_session)
        planning = HouseholdPlanning(
            household_id=household.household_id,
            income_years=10,
        )
        db_session.add(planning)
        db_session.flush()

        result = _assemble_income_department_payload(
            db_session, household.household_id
        )
        assert result["desiredIncomeYears"] == 10
        assert result["incomeNeedTravel"] is None
        assert result["otherGoalsAndNotes"] is None
        assert result["explanation"] is None
        assert result["wealthCoachNotes"] is None
        assert result["comfortSpectrum"] == {"isOnFile": False}
        assert result["referencedDocuments"] == []
