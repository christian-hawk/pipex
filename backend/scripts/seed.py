#!/usr/bin/env python
"""Seed external_data + auth tables for development/demo."""

import argparse
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path
from uuid import UUID

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.db.models.auth import User
from src.db.models.compass import CompassSnapshot
from src.db.models.external_data import (
    Account,
    AccountBeneficiary,
    Household,
    HouseholdMember,
    Meeting,
    MeetingParticipant,
    Person,
)
from src.db.session import SessionLocal

# ---------------------------------------------------------------------------
# Fixed UUIDs
# ---------------------------------------------------------------------------
USER_IDS = [UUID(f"00000000-0000-4000-a000-00000000000{i}") for i in range(1, 6)]
HOUSEHOLD_IDS = [UUID(f"00000000-0000-4000-b000-00000000000{i}") for i in range(1, 4)]
PERSON_IDS = [UUID(f"00000000-0000-4000-c000-00000000000{i}") for i in range(1, 6)]
ACCOUNT_IDS = [UUID(f"00000000-0000-4000-d000-00000000000{i}") for i in range(1, 6)]
MEETING_IDS = [UUID(f"00000000-0000-4000-e000-00000000000{i}") for i in range(1, 4)]


# ---------------------------------------------------------------------------
# Seed
# ---------------------------------------------------------------------------
def seed(db):  # noqa: C901
    users = [
        User(user_id=USER_IDS[0], email="sarah.johnson@evexia.com", role="advisor", display_name="Sarah Johnson"),
        User(user_id=USER_IDS[1], email="mike.chen@evexia.com", role="advisor", display_name="Mike Chen"),
        User(user_id=USER_IDS[2], email="lisa.park@evexia.com", role="ops", display_name="Lisa Park"),
        User(user_id=USER_IDS[3], email="david.miller@evexia.com", role="admin", display_name="David Miller"),
        User(user_id=USER_IDS[4], email="ana.torres@evexia.com", role="viewer", display_name="Ana Torres"),
    ]

    households = [
        Household(
            household_id=HOUSEHOLD_IDS[0],
            name="Smith Household",
            net_worth=Decimal("2500000.00"),
            primary_residence_value=Decimal("650000.00"),
            risk_tolerance="moderate",
        ),
        Household(
            household_id=HOUSEHOLD_IDS[1],
            name="Garcia Household",
            net_worth=Decimal("850000.00"),
            primary_residence_value=Decimal("320000.00"),
            risk_tolerance="conservative",
        ),
        Household(
            household_id=HOUSEHOLD_IDS[2],
            name="Williams Household",
            net_worth=Decimal("4200000.00"),
            primary_residence_value=Decimal("1100000.00"),
            risk_tolerance="growth",
        ),
    ]

    persons = [
        Person(
            person_id=PERSON_IDS[0],
            first_name="John",
            last_name="Smith",
            dob=date(1965, 8, 22),
            email="john.smith@email.com",
            vulnerability_flag=False,
            tax_sensitive_udf=True,
            is_accounting_client=True,
        ),
        Person(
            person_id=PERSON_IDS[1],
            first_name="Jane",
            last_name="Smith",
            dob=date(1968, 3, 15),
            email="jane.smith@email.com",
            vulnerability_flag=False,
            tax_sensitive_udf=True,
            is_accounting_client=True,
        ),
        Person(
            person_id=PERSON_IDS[2],
            first_name="Carlos",
            last_name="Garcia",
            dob=date(1972, 11, 30),
            email="carlos.garcia@email.com",
            vulnerability_flag=False,
            tax_sensitive_udf=False,
            is_accounting_client=False,
        ),
        Person(
            person_id=PERSON_IDS[3],
            first_name="Robert",
            last_name="Williams",
            dob=date(1958, 1, 10),
            email="robert.williams@email.com",
            vulnerability_flag=False,
            tax_sensitive_udf=True,
            is_accounting_client=True,
        ),
        Person(
            person_id=PERSON_IDS[4],
            first_name="Margaret",
            last_name="Williams",
            dob=date(1960, 5, 25),
            email="margaret.williams@email.com",
            vulnerability_flag=True,
            tax_sensitive_udf=True,
            is_accounting_client=True,
        ),
    ]

    household_members = [
        HouseholdMember(household_id=HOUSEHOLD_IDS[0], person_id=PERSON_IDS[0], client_index=1),
        HouseholdMember(household_id=HOUSEHOLD_IDS[0], person_id=PERSON_IDS[1], client_index=2),
        HouseholdMember(household_id=HOUSEHOLD_IDS[1], person_id=PERSON_IDS[2], client_index=1),
        HouseholdMember(household_id=HOUSEHOLD_IDS[2], person_id=PERSON_IDS[3], client_index=1),
        HouseholdMember(household_id=HOUSEHOLD_IDS[2], person_id=PERSON_IDS[4], client_index=2),
    ]

    accounts = [
        Account(
            account_id=ACCOUNT_IDS[0],
            household_id=HOUSEHOLD_IDS[0],
            owner_id=PERSON_IDS[0],
            name="Smith Joint Brokerage",
            balance=Decimal("1250000.00"),
            cumulative_distributions=Decimal("85000.00"),
        ),
        Account(
            account_id=ACCOUNT_IDS[1],
            household_id=HOUSEHOLD_IDS[0],
            owner_id=PERSON_IDS[1],
            name="Smith IRA",
            balance=Decimal("450000.00"),
            cumulative_distributions=Decimal("12000.00"),
        ),
        Account(
            account_id=ACCOUNT_IDS[2],
            household_id=HOUSEHOLD_IDS[1],
            owner_id=PERSON_IDS[2],
            name="Garcia 401k",
            balance=Decimal("620000.00"),
            cumulative_distributions=Decimal("0.00"),
        ),
        Account(
            account_id=ACCOUNT_IDS[3],
            household_id=HOUSEHOLD_IDS[2],
            owner_id=PERSON_IDS[3],
            name="Williams Trust",
            balance=Decimal("2800000.00"),
            cumulative_distributions=Decimal("150000.00"),
        ),
        Account(
            account_id=ACCOUNT_IDS[4],
            household_id=HOUSEHOLD_IDS[2],
            owner_id=PERSON_IDS[4],
            name="Williams Roth IRA",
            balance=Decimal("380000.00"),
            cumulative_distributions=Decimal("0.00"),
        ),
    ]

    beneficiaries = [
        AccountBeneficiary(account_id=ACCOUNT_IDS[0], person_id=PERSON_IDS[1], share_pct=Decimal("100.00")),
        AccountBeneficiary(account_id=ACCOUNT_IDS[1], person_id=PERSON_IDS[0], share_pct=Decimal("100.00")),
        AccountBeneficiary(account_id=ACCOUNT_IDS[3], person_id=PERSON_IDS[4], share_pct=Decimal("50.00")),
        AccountBeneficiary(account_id=ACCOUNT_IDS[3], person_id=PERSON_IDS[3], share_pct=Decimal("50.00")),
    ]

    meetings = [
        Meeting(
            meeting_id=MEETING_IDS[0],
            household_id=HOUSEHOLD_IDS[0],
            meeting_type="wealth_coaching",
            meeting_date=date(2025, 3, 15),
            team_notes="Q1 review - focus on income allocation",
        ),
        Meeting(
            meeting_id=MEETING_IDS[1],
            household_id=HOUSEHOLD_IDS[1],
            meeting_type="investment",
            meeting_date=date(2025, 4, 1),
            team_notes="Initial investment review",
        ),
        Meeting(
            meeting_id=MEETING_IDS[2],
            household_id=HOUSEHOLD_IDS[2],
            meeting_type="wealth_coaching",
            meeting_date=date(2025, 3, 20),
            team_notes="Estate planning follow-up",
        ),
    ]

    meeting_participants = [
        MeetingParticipant(meeting_id=MEETING_IDS[0], person_id=PERSON_IDS[0]),
        MeetingParticipant(meeting_id=MEETING_IDS[0], person_id=PERSON_IDS[1]),
        MeetingParticipant(meeting_id=MEETING_IDS[1], person_id=PERSON_IDS[2]),
        MeetingParticipant(meeting_id=MEETING_IDS[2], person_id=PERSON_IDS[3]),
        MeetingParticipant(meeting_id=MEETING_IDS[2], person_id=PERSON_IDS[4]),
    ]

    # Flush in dependency order to satisfy FK constraints
    parent_entities = users + households + persons
    for entity in parent_entities:
        db.merge(entity)
    db.flush()

    child_entities = household_members + accounts + meetings
    for entity in child_entities:
        db.merge(entity)
    db.flush()

    leaf_entities = beneficiaries + meeting_participants
    for entity in leaf_entities:
        db.merge(entity)

    total = len(parent_entities) + len(child_entities) + len(leaf_entities)
    print(f"Seeded {total} records.")


# ---------------------------------------------------------------------------
# Refresh — simulate external source changes
# ---------------------------------------------------------------------------
def refresh(db):
    changed = 0

    smith_household = db.get(Household, HOUSEHOLD_IDS[0])
    if smith_household:
        smith_household.net_worth = Decimal("2580000.00")
        changed += 1

    smith_brokerage = db.get(Account, ACCOUNT_IDS[0])
    if smith_brokerage:
        smith_brokerage.balance = Decimal("1290000.00")
        changed += 1

    williams_household = db.get(Household, HOUSEHOLD_IDS[2])
    if williams_household:
        williams_household.risk_tolerance = "aggressive"
        changed += 1

    margaret = db.get(Person, PERSON_IDS[4])
    if margaret:
        margaret.vulnerability_flag = False
        changed += 1

    print(f"Refreshed {changed} fields (simulating external source changes).")


# ---------------------------------------------------------------------------
# Reset — delete seed data in reverse dependency order
# ---------------------------------------------------------------------------
def reset(db):
    deleted = 0

    # Compass snapshots referencing seed meetings
    from sqlalchemy import select

    snapshot_ids = db.scalars(
        select(CompassSnapshot.report_id).where(
            CompassSnapshot.meeting_id.in_(MEETING_IDS)
        )
    ).all()
    for report_id in snapshot_ids:
        snapshot = db.get(CompassSnapshot, report_id)
        if snapshot:
            db.delete(snapshot)
            deleted += 1
    db.flush()

    # Leaf tables
    for meeting_id in MEETING_IDS:
        for person_id in PERSON_IDS:
            participant = db.get(MeetingParticipant, (meeting_id, person_id))
            if participant:
                db.delete(participant)
                deleted += 1

    for account_id in ACCOUNT_IDS:
        for person_id in PERSON_IDS:
            beneficiary = db.get(AccountBeneficiary, (account_id, person_id))
            if beneficiary:
                db.delete(beneficiary)
                deleted += 1
    db.flush()

    # Child tables
    for meeting_id in MEETING_IDS:
        meeting = db.get(Meeting, meeting_id)
        if meeting:
            db.delete(meeting)
            deleted += 1

    for account_id in ACCOUNT_IDS:
        account = db.get(Account, account_id)
        if account:
            db.delete(account)
            deleted += 1

    for household_id in HOUSEHOLD_IDS:
        for person_id in PERSON_IDS:
            member = db.get(HouseholdMember, (household_id, person_id))
            if member:
                db.delete(member)
                deleted += 1
    db.flush()

    # Parent tables
    for person_id in PERSON_IDS:
        person = db.get(Person, person_id)
        if person:
            db.delete(person)
            deleted += 1

    for household_id in HOUSEHOLD_IDS:
        household = db.get(Household, household_id)
        if household:
            db.delete(household)
            deleted += 1

    for user_id in USER_IDS:
        user = db.get(User, user_id)
        if user:
            db.delete(user)
            deleted += 1

    print(f"Deleted {deleted} seed records.")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Seed development data.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--refresh", action="store_true", help="Simulate external source changes")
    group.add_argument("--reset", action="store_true", help="Remove all seed data")
    args = parser.parse_args()

    db = SessionLocal()
    try:
        if args.reset:
            reset(db)
        elif args.refresh:
            refresh(db)
        else:
            seed(db)
        db.commit()
        print("Done.")
    except Exception as exc:
        db.rollback()
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
