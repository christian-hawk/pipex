"""Entity resolver: maps extraction results from Redtail/Orion to PostgreSQL entities.

Implements upsert-on-external-ID patterns so the pipeline is idempotent.
"""

import logging
from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import func
from sqlalchemy.orm import Session

from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.account_beneficiaries import AccountBeneficiary
from src.db.models.external_data.accounts import Account
from src.db.models.external_data.household_members import HouseholdMember
from src.db.models.external_data.households import Household
from src.db.models.external_data.meetings import Meeting
from src.db.models.external_data.persons import Person

logger = logging.getLogger(__name__)


def _parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        if "T" in value:
            value = value.split("T")[0]
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def _parse_name(full_name: str | None) -> tuple[str, str]:
    """Split 'First Last' into (first, last). Falls back gracefully."""
    if not full_name:
        return ("Unknown", "Unknown")
    parts = full_name.strip().split(None, 1)
    first = parts[0] if parts else "Unknown"
    last = parts[1] if len(parts) > 1 else ""
    return first, last


def resolve_person_from_redtail(
    db: Session,
    redtail_contact_id: str,
    demographics: dict[str, Any],
) -> Person:
    """Upsert a Person from Redtail demographics data.

    Looks up by redtail_id; creates if missing, updates if found.
    """
    person = (
        db.query(Person)
        .filter(Person.redtail_id == redtail_contact_id)
        .first()
    )

    first, last = _parse_name(demographics.get("client_name"))
    dob = _parse_date(demographics.get("client_dob"))
    email = demographics.get("email")
    phone = demographics.get("phone")
    tax_sensitive = "Tax Sensitive" in (demographics.get("tags") or [])

    if person is None:
        person = Person(
            person_id=uuid4(),
            redtail_id=redtail_contact_id,
            first_name=first,
            last_name=last,
            dob=dob,
            email=email,
            phone=phone,
            tax_sensitive_udf=tax_sensitive,
        )
        db.add(person)
        logger.info("Created person %s (redtail_id=%s)", person.person_id, redtail_contact_id)
    else:
        person.first_name = first
        person.last_name = last
        person.dob = dob or person.dob
        person.email = email or person.email
        person.phone = phone or person.phone
        person.tax_sensitive_udf = tax_sensitive
        person.updated_at = func.now()
        logger.info("Updated person %s (redtail_id=%s)", person.person_id, redtail_contact_id)

    db.flush()
    return person


def resolve_spouse(
    db: Session,
    demographics: dict[str, Any],
    household_id: UUID,
    primary_redtail_id: str,
) -> Person | None:
    """Create or update spouse Person if demographics include spouse data."""
    spouse_name = demographics.get("spouse_name")
    if not spouse_name:
        return None

    # Use a derived redtail_id for the spouse
    spouse_redtail_id = f"{primary_redtail_id}-spouse"
    person = (
        db.query(Person)
        .filter(Person.redtail_id == spouse_redtail_id)
        .first()
    )

    first, last = _parse_name(spouse_name)
    dob = _parse_date(demographics.get("spouse_dob"))

    if person is None:
        person = Person(
            person_id=uuid4(),
            redtail_id=spouse_redtail_id,
            first_name=first,
            last_name=last,
            dob=dob,
        )
        db.add(person)
        logger.info("Created spouse %s (redtail_id=%s)", person.person_id, spouse_redtail_id)
    else:
        person.first_name = first
        person.last_name = last
        person.dob = dob or person.dob
        person.updated_at = func.now()

    db.flush()
    return person


def resolve_household(
    db: Session,
    redtail_contact_id: str,
    household_name: str,
    net_worth: float | None = None,
    phone: str | None = None,
    email: str | None = None,
    address: dict[str, str] | None = None,
    primary_residence_value: float | None = None,
    risk_tolerance: str | None = None,
    client_since: str | None = None,
    referral_source: str | None = None,
    marital_status: str | None = None,
    gender: str | None = None,
    referred_by: str | None = None,
    servicing_advisor: str | None = None,
    writing_advisor: str | None = None,
) -> Household:
    """Upsert a Household by redtail_household_id."""
    household = (
        db.query(Household)
        .filter(Household.redtail_household_id == redtail_contact_id)
        .first()
    )

    if household is None:
        household = Household(
            household_id=uuid4(),
            redtail_household_id=redtail_contact_id,
            name=household_name,
            net_worth=Decimal(str(net_worth)) if net_worth else None,
            primary_phone=phone,
            primary_email=email,
            address_street=address.get("street") if address else None,
            address_city=address.get("city") if address else None,
            address_state=address.get("state") if address else None,
            address_zip=address.get("zip") if address else None,
            primary_residence_value=Decimal(str(primary_residence_value)) if primary_residence_value else None,
            risk_tolerance=risk_tolerance,
            client_since=client_since,
            referral_source=referral_source,
            marital_status=marital_status,
            gender=gender,
            referred_by=referred_by,
            servicing_advisor=servicing_advisor,
            writing_advisor=writing_advisor,
        )
        db.add(household)
        logger.info("Created household %s (%s)", household.household_id, household_name)
    else:
        household.name = household_name
        if net_worth is not None:
            household.net_worth = Decimal(str(net_worth))
        if phone:
            household.primary_phone = phone
        if email:
            household.primary_email = email
        if address:
            household.address_street = address.get("street")
            household.address_city = address.get("city")
            household.address_state = address.get("state")
            household.address_zip = address.get("zip")
        if primary_residence_value is not None:
            household.primary_residence_value = Decimal(str(primary_residence_value))
        if risk_tolerance:
            household.risk_tolerance = risk_tolerance
        if client_since:
            household.client_since = client_since
        if referral_source:
            household.referral_source = referral_source
        if marital_status:
            household.marital_status = marital_status
        if gender:
            household.gender = gender
        if referred_by:
            household.referred_by = referred_by
        if servicing_advisor:
            household.servicing_advisor = servicing_advisor
        if writing_advisor:
            household.writing_advisor = writing_advisor
        household.updated_at = func.now()

    db.flush()
    return household


def link_member(db: Session, household_id: UUID, person_id: UUID, client_index: int) -> None:
    """Ensure a HouseholdMember link exists."""
    existing = (
        db.query(HouseholdMember)
        .filter(
            HouseholdMember.household_id == household_id,
            HouseholdMember.person_id == person_id,
        )
        .first()
    )
    if existing is None:
        db.add(HouseholdMember(
            household_id=household_id,
            person_id=person_id,
            client_index=client_index,
        ))
        db.flush()


def resolve_accounts(
    db: Session,
    orion_accounts: list[dict[str, Any]],
    household_id: UUID,
    owner_id: UUID,
) -> list[Account]:
    """Upsert Account records from Orion extraction data."""
    resolved: list[Account] = []

    for acct_data in orion_accounts:
        ext_id = str(acct_data.get("account_id", ""))
        if not ext_id:
            continue

        account = (
            db.query(Account)
            .filter(Account.external_account_id == ext_id)
            .first()
        )

        balance = Decimal(str(acct_data.get("balance", 0)))
        name = acct_data.get("account_name", f"Account {ext_id}")
        acct_type = acct_data.get("account_type", "")
        is_qualified = acct_data.get("qualified", False)
        beneficiaries_text = acct_data.get("beneficiaries_text")

        if account is None:
            account = Account(
                account_id=uuid4(),
                external_account_id=ext_id,
                household_id=household_id,
                owner_id=owner_id,
                name=name,
                balance=balance,
                account_type=acct_type,
                is_qualified=is_qualified,
                beneficiaries_text=beneficiaries_text,
            )
            db.add(account)
            logger.info("Created account %s (ext=%s, balance=%s)", account.account_id, ext_id, balance)
        else:
            account.name = name
            account.balance = balance
            account.account_type = acct_type
            account.is_qualified = is_qualified
            account.beneficiaries_text = beneficiaries_text
            account.household_id = household_id
            account.owner_id = owner_id
            account.updated_at = func.now()

        db.flush()

        # Handle structured beneficiaries if provided
        if "beneficiaries" in acct_data and isinstance(acct_data["beneficiaries"], list):
            # Clear existing beneficiaries for this account
            db.query(AccountBeneficiary).filter(
                AccountBeneficiary.account_id == account.account_id
            ).delete()

            # Add new beneficiaries
            for ben_data in acct_data["beneficiaries"]:
                # Look up beneficiary person by Orion ID or name
                person_id = None

                # Try to find by Orion key
                orion_key = ben_data.get("orion_key")
                if orion_key:
                    person = db.query(Person).filter(Person.orion_key == orion_key).first()
                    if person:
                        person_id = person.person_id

                # If person found, create beneficiary link
                if person_id:
                    share_pct = ben_data.get("share_percentage")
                    ben_link = AccountBeneficiary(
                        account_id=account.account_id,
                        person_id=person_id,
                        share_pct=Decimal(str(share_pct)) if share_pct else None,
                    )
                    db.add(ben_link)
                    logger.info(
                        "Added beneficiary %s to account %s (share: %s%%)",
                        person_id,
                        account.account_id,
                        share_pct,
                    )

            db.flush()

        resolved.append(account)

    return resolved


def resolve_meeting(
    db: Session,
    household_id: UUID,
    meeting_id_str: str | None = None,
    meeting_type: str = "review",
    meeting_series: str | None = None,
    meeting_agenda: str | None = None,
    meeting_location: str | None = None,
) -> Meeting:
    """Create or return a meeting record for this extraction run.

    If meeting_id_str is a valid UUID, use it as the primary key so the
    frontend can later look up the meeting (and its compass snapshot) by
    the same ID it originally sent.  Also idempotent — returns an existing
    meeting when one with that ID already exists.
    """
    # Determine the meeting_id to use
    use_id: UUID | None = None
    if meeting_id_str:
        try:
            use_id = UUID(meeting_id_str)
        except ValueError:
            pass  # not a valid UUID, generate one

    # Check for existing meeting (idempotency)
    if use_id:
        existing = db.query(Meeting).filter(Meeting.meeting_id == use_id).first()
        if existing:
            # Update household link if it changed
            if existing.household_id != household_id:
                existing.household_id = household_id
            # Update meeting metadata if provided
            if meeting_series:
                existing.meeting_series = meeting_series
            if meeting_agenda:
                existing.meeting_agenda = meeting_agenda
            if meeting_location:
                existing.meeting_location = meeting_location
            db.flush()
            logger.info("Reusing existing meeting %s for household %s", existing.meeting_id, household_id)
            return existing

    meeting = Meeting(
        meeting_id=use_id or uuid4(),
        household_id=household_id,
        meeting_type=meeting_type,
        external_event_id=meeting_id_str,
        meeting_date=date.today(),
        meeting_series=meeting_series,
        meeting_agenda=meeting_agenda,
        meeting_location=meeting_location,
    )
    db.add(meeting)
    db.flush()
    logger.info("Created meeting %s for household %s", meeting.meeting_id, household_id)
    return meeting


def create_compass_snapshot(
    db: Session,
    meeting: Meeting,
    payload: dict[str, Any],
    trigger_type: str = "step_function",
    created_by: UUID | None = None,
) -> CompassSnapshot:
    """Create a CompassSnapshot from the assembled payload."""
    snapshot = CompassSnapshot(
        report_id=uuid4(),
        meeting_id=meeting.meeting_id,
        trigger_type=trigger_type,
        status="draft",
        created_by=created_by,
        payload=payload,
    )
    db.add(snapshot)
    db.flush()
    logger.info("Created compass snapshot %s for meeting %s", snapshot.report_id, meeting.meeting_id)
    return snapshot


def persist_extraction_results(
    db: Session,
    consolidated_data: dict[str, Any],
    redtail_contact_id: str | None = None,
    meeting_id_str: str | None = None,
    rmd_calculations: dict[str, Any] | None = None,
) -> CompassSnapshot:
    """Full persistence pipeline: resolve entities and create compass snapshot.

    Takes the consolidated output from the Lambda pipeline and writes
    everything to PostgreSQL in a single transaction.
    """
    demographics = consolidated_data.get("demographics", {})
    portfolio = consolidated_data.get("portfolio", {})
    accounts_data = consolidated_data.get("accounts", [])

    # 1. Resolve primary person
    contact_id = redtail_contact_id or demographics.get("email") or "unknown"
    # Ensure contact_id is string to match database VARCHAR type
    if contact_id is not None:
        contact_id = str(contact_id)
    person = resolve_person_from_redtail(db, contact_id, demographics)

    # 2. Resolve household
    last_name = person.last_name or "Unknown"
    household_name = f"{last_name} Household"
    aum_total = portfolio.get("aum_total", 0)

    # Extract contact info from demographics
    phone = demographics.get("phone")
    email = demographics.get("email")
    address_data = demographics.get("address")
    if isinstance(address_data, str):
        # If address is a string, parse it
        address_dict = {"street": address_data, "city": None, "state": None, "zip": None}
    elif isinstance(address_data, dict):
        address_dict = address_data
    else:
        address_dict = None

    primary_residence_value = demographics.get("primary_residence_value")
    risk_tolerance = demographics.get("risk_tolerance")
    client_since = demographics.get("client_since")
    referral_source = demographics.get("referral_source")

    # Phase 2 fields
    marital_status = demographics.get("marital_status")
    gender = demographics.get("gender")
    referred_by = demographics.get("referred_by")
    servicing_advisor = demographics.get("servicing_advisor")
    writing_advisor = demographics.get("writing_advisor")

    household = resolve_household(
        db,
        contact_id,
        household_name,
        net_worth=aum_total,
        phone=phone,
        email=email,
        address=address_dict,
        primary_residence_value=primary_residence_value,
        risk_tolerance=risk_tolerance,
        client_since=client_since,
        referral_source=referral_source,
        marital_status=marital_status,
        gender=gender,
        referred_by=referred_by,
        servicing_advisor=servicing_advisor,
        writing_advisor=writing_advisor,
    )

    # 3. Link primary member
    link_member(db, household.household_id, person.person_id, client_index=0)

    # 4. Resolve spouse if present
    spouse = resolve_spouse(db, demographics, household.household_id, contact_id)
    if spouse:
        link_member(db, household.household_id, spouse.person_id, client_index=1)

    # 5. Resolve accounts from Orion
    resolved_accounts = resolve_accounts(db, accounts_data, household.household_id, person.person_id)

    # 6. Create meeting with metadata from consolidated data
    meeting_data = consolidated_data.get("meeting", {})
    meeting_series = meeting_data.get("series")
    meeting_agenda = meeting_data.get("agenda")
    meeting_location = meeting_data.get("location")

    meeting = resolve_meeting(
        db,
        household.household_id,
        meeting_id_str,
        meeting_series=meeting_series,
        meeting_agenda=meeting_agenda,
        meeting_location=meeting_location,
    )

    # 7. Assemble compass payload (same structure as compass.py)
    from src.services.compass import assemble_compass_payload
    payload = assemble_compass_payload(db, meeting)

    # Enrich with extraction-specific data not in DB
    payload["extraction"] = {
        "demographics_raw": demographics,
        "portfolio": portfolio,
        "rmd_calculations": rmd_calculations,
        "metadata": consolidated_data.get("metadata", {}),
    }

    # 8. Create compass snapshot
    snapshot = create_compass_snapshot(db, meeting, payload, trigger_type="step_function")

    db.commit()
    logger.info(
        "Persisted extraction: person=%s, household=%s, accounts=%d, snapshot=%s",
        person.person_id, household.household_id, len(resolved_accounts), snapshot.report_id,
    )

    return snapshot
