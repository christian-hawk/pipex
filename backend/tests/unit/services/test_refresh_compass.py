"""Unit tests for the refresh_compass service function."""

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from src.db.models.app.household_documents import HouseholdDocument
from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.households import Household
from src.db.models.external_data.meetings import Meeting
from src.services.compass import (
    CompassFinalizedError,
    CompassNotFoundError,
    assemble_compass_payload,
    refresh_compass,
)


def _create_snapshot(
    db_session: Session,
    payload: dict | None = None,
    status: str = "draft",
) -> CompassSnapshot:
    """Insert a CompassSnapshot with required meeting and household."""
    household = Household(household_id=uuid4(), name="Test Household")
    db_session.add(household)
    db_session.flush()

    meeting = Meeting(
        meeting_id=uuid4(),
        household_id=household.household_id,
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
        payload=payload or {},
    )
    db_session.add(snapshot)
    db_session.flush()
    return snapshot


def _create_snapshot_from_fixture(
    db_session: Session,
    fixture: dict,
    status: str = "draft",
) -> CompassSnapshot:
    """Create a snapshot with payload assembled from full fixture data."""
    meeting = fixture["meeting"]
    payload = assemble_compass_payload(db_session, meeting)
    snapshot = CompassSnapshot(
        report_id=uuid4(),
        meeting_id=meeting.meeting_id,
        trigger_type="manual",
        status=status,
        payload=payload,
    )
    db_session.add(snapshot)
    db_session.flush()
    return snapshot


class TestRefreshCompassNotFound:
    """Error path: refresh non-existent compass raises CompassNotFoundError."""

    def test_random_uuid_raises_not_found(self, db_session: Session) -> None:
        with pytest.raises(CompassNotFoundError):
            refresh_compass(db_session, uuid4())


class TestRefreshCompassFinalized:
    """Error path: refresh finalized compass raises CompassFinalizedError."""

    def test_finalized_compass_raises_error(self, db_session: Session) -> None:
        snapshot = _create_snapshot(db_session, status="finalized")
        with pytest.raises(CompassFinalizedError):
            refresh_compass(db_session, snapshot.report_id)


class TestRefreshCompassDetectsChanges:
    """Happy path: refresh detects external data changes."""

    def test_changed_net_worth_detected(
        self, db_session: Session, compass_full_fixture: dict
    ) -> None:
        snapshot = _create_snapshot_from_fixture(db_session, compass_full_fixture)
        original_amount = snapshot.payload["household"]["netWorth"]["amount"]

        household = compass_full_fixture["household"]
        household.net_worth = Decimal("999999.00")
        db_session.flush()

        changes = refresh_compass(db_session, snapshot.report_id)

        assert len(changes) == 1
        assert changes[0]["field"] == "household.netWorth.amount"
        assert changes[0]["from"] == original_amount
        assert changes[0]["to"] == 999999.0

    def test_no_changes_returns_empty(
        self, db_session: Session, compass_full_fixture: dict
    ) -> None:
        snapshot = _create_snapshot_from_fixture(db_session, compass_full_fixture)

        changes = refresh_compass(db_session, snapshot.report_id)

        assert changes == []

    def test_snapshot_payload_unmodified_after_refresh(
        self, db_session: Session, compass_full_fixture: dict
    ) -> None:
        snapshot = _create_snapshot_from_fixture(db_session, compass_full_fixture)
        original_payload = dict(snapshot.payload)

        household = compass_full_fixture["household"]
        household.net_worth = Decimal("999999.00")
        db_session.flush()

        refresh_compass(db_session, snapshot.report_id)

        db_session.refresh(snapshot)
        assert snapshot.payload == original_payload

    def test_multi_section_changes_all_reported(
        self, db_session: Session, compass_full_fixture: dict
    ) -> None:
        snapshot = _create_snapshot_from_fixture(db_session, compass_full_fixture)

        household = compass_full_fixture["household"]
        household.net_worth = Decimal("999999.00")
        household.risk_tolerance = "aggressive"
        db_session.flush()

        changes = refresh_compass(db_session, snapshot.report_id)
        changed_fields = {c["field"] for c in changes}

        assert "household.netWorth.amount" in changed_fields
        assert "household.riskProfile" in changed_fields
        assert len(changes) == 2

    def test_changed_income_need_travel_detected(
        self, db_session: Session, compass_full_fixture: dict
    ) -> None:
        snapshot = _create_snapshot_from_fixture(db_session, compass_full_fixture)

        planning = compass_full_fixture["planning"]
        planning.income_need_travel = Decimal("50000.00")
        db_session.flush()

        changes = refresh_compass(db_session, snapshot.report_id)
        changed_fields = {c["field"] for c in changes}

        assert "household.incomeDepartment.incomeNeedTravel" in changed_fields

    def test_changed_comfort_spectrum_detected(
        self, db_session: Session, compass_full_fixture: dict
    ) -> None:
        snapshot = _create_snapshot_from_fixture(db_session, compass_full_fixture)

        planning = compass_full_fixture["planning"]
        planning.comfort_spectrum_on_file = False
        db_session.flush()

        changes = refresh_compass(db_session, snapshot.report_id)
        changed_fields = {c["field"] for c in changes}

        assert "household.incomeDepartment.comfortSpectrum.isOnFile" in changed_fields

    def test_added_document_detected(
        self, db_session: Session, compass_full_fixture: dict
    ) -> None:
        snapshot = _create_snapshot_from_fixture(db_session, compass_full_fixture)

        new_doc = HouseholdDocument(
            document_id=uuid4(),
            household_id=compass_full_fixture["household"].household_id,
            name="New Report",
            doc_type="spreadsheet",
            uri="https://docs.evexia.com/new-report",
        )
        db_session.add(new_doc)
        db_session.flush()

        changes = refresh_compass(db_session, snapshot.report_id)
        changed_fields = {c["field"] for c in changes}

        assert "household.incomeDepartment.referencedDocuments" in changed_fields
