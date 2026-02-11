"""Compass business logic for creating and managing compass reports."""

import logging
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.db.models.app.client_assumptions import ClientAssumption
from src.db.models.app.household_documents import HouseholdDocument
from src.db.models.app.household_planning import HouseholdPlanning
from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.account_beneficiaries import AccountBeneficiary
from src.db.models.external_data.accounts import Account
from src.db.models.external_data.household_members import HouseholdMember
from src.db.models.external_data.households import Household
from src.db.models.external_data.meetings import Meeting
from src.db.models.external_data.persons import Person
from src.schemas.compass import CompassSummary, DataFetchResult
from src.services.data_fetcher import DataFetcherService

logger = logging.getLogger(__name__)


class ActivityNotFoundError(Exception):

    def __init__(self, activity_id: UUID) -> None:
        self.activity_id = activity_id
        super().__init__(f"Activity not found: {activity_id}")


class CompassAlreadyExistsError(Exception):

    def __init__(self, meeting_id: UUID) -> None:
        self.meeting_id = meeting_id
        super().__init__(f"Compass already exists for meeting: {meeting_id}")


class ActivityHasNoHouseholdError(Exception):

    def __init__(self, activity_id: UUID) -> None:
        self.activity_id = activity_id
        super().__init__(f"Activity has no household: {activity_id}")


class CompassNotFoundError(Exception):

    def __init__(self, report_id: UUID) -> None:
        self.report_id = report_id
        super().__init__(f"Compass not found: {report_id}")


class CompassFinalizedError(Exception):

    def __init__(self, report_id: UUID) -> None:
        self.report_id = report_id
        super().__init__(f"Compass is finalized and cannot be modified: {report_id}")


def get_activity_with_household(db: Session, activity_id: UUID) -> Meeting:
    meeting = db.query(Meeting).filter(Meeting.meeting_id == activity_id).first()
    if meeting is None:
        raise ActivityNotFoundError(activity_id)
    return meeting


async def invoke_data_fetcher(
    fetcher: DataFetcherService, activity_id: UUID
) -> DataFetchResult:
    try:
        result = await fetcher.fetch_data_for_activity(activity_id)
    except Exception:
        logger.warning("Data fetcher failed for activity %s", activity_id)
        return DataFetchResult(
            status="failed", activity_id=activity_id, errors=["Data fetch failed"]
        )
    if result.status == "failed":
        logger.warning(
            "Data fetcher returned failure for activity %s: %s",
            activity_id,
            result.errors,
        )
    return result


def _assemble_meeting_payload(meeting: Meeting) -> dict:
    return {
        "id": str(meeting.meeting_id),
        "date": str(meeting.meeting_date),
        "teamNotes": meeting.team_notes,
        "meetingSeries": meeting.meeting_series,
        "agenda": meeting.meeting_agenda,
        "location": meeting.meeting_location,
    }


def _fetch_assumptions_by_person(
    db: Session, person_ids: list[UUID]
) -> dict[UUID, ClientAssumption]:
    if not person_ids:
        return {}
    rows = (
        db.query(ClientAssumption)
        .filter(ClientAssumption.person_id.in_(person_ids))
        .all()
    )
    return {a.person_id: a for a in rows}


def _assemble_clients_payload(
    persons: list[Person],
    assumptions_by_person: dict[UUID, ClientAssumption],
) -> list[dict]:
    clients = []
    for person in persons:
        assumption = assumptions_by_person.get(person.person_id)
        clients.append({
            "id": str(person.person_id),
            "firstName": person.first_name,
            "lastName": person.last_name,
            "email": person.email,
            "phone": person.phone,
            "dateOfBirth": str(person.dob) if person.dob else None,
            "dateOfRetirement": str(assumption.dor) if assumption and assumption.dor else None,
            "isVulnerable": person.vulnerability_flag,
            "hasCapacityIssues": assumption.diminished_capacity if assumption else False,
            "isTaxSensitive": person.tax_sensitive_udf,
        })
    return clients


def _assemble_accounts_payload(db: Session, household_id: UUID) -> list[dict]:
    rows = db.query(Account).filter(Account.household_id == household_id).all()
    accounts = []
    for acct in rows:
        # Get beneficiaries for this account
        beneficiaries_list = []
        beneficiary_rows = (
            db.query(AccountBeneficiary, Person)
            .join(Person, AccountBeneficiary.person_id == Person.person_id)
            .filter(AccountBeneficiary.account_id == acct.account_id)
            .all()
        )

        for ben_link, person in beneficiary_rows:
            beneficiaries_list.append({
                "id": str(person.person_id),
                "name": f"{person.first_name} {person.last_name}",
                "firstName": person.first_name,
                "lastName": person.last_name,
                "sharePercentage": float(ben_link.share_pct) if ben_link.share_pct else None,
            })

        accounts.append({
            "id": str(acct.account_id),
            "name": acct.name,
            "accountType": acct.account_type,
            "isQualified": acct.is_qualified if acct.is_qualified is not None else False,
            "balance": float(acct.balance),
            "cumulativeDistributions": (
                float(acct.cumulative_distributions)
                if acct.cumulative_distributions
                else 0
            ),
            "beneficiaries": beneficiaries_list,
            "beneficiariesText": acct.beneficiaries_text,
        })
    return accounts


def _assemble_estate_plan_payload(
    assumptions_by_person: dict[UUID, ClientAssumption],
) -> dict:
    assumptions = list(assumptions_by_person.values())
    has_plan = any(a.estate_done_through_evexia for a in assumptions)
    docs_on_file = any(a.docs_on_file for a in assumptions)
    poa_active = any(a.poa_active for a in assumptions)
    return {
        "hasPlan": has_plan,
        "isManagedByEvexia": has_plan,
        "areDocumentsOnFile": docs_on_file,
        "powerOfAttorney": {
            "hasFinancialPOA": poa_active,
            "status": "active" if poa_active else "none",
        },
    }


def _fetch_referenced_documents(db: Session, household_id: UUID) -> list[dict]:
    documents = (
        db.query(HouseholdDocument)
        .filter(HouseholdDocument.household_id == household_id)
        .all()
    )
    return [
        {"name": doc.name, "type": doc.doc_type, "uri": doc.uri}
        for doc in documents
    ]


def _assemble_income_department_payload(
    db: Session, household_id: UUID
) -> dict:
    planning = (
        db.query(HouseholdPlanning)
        .filter(HouseholdPlanning.household_id == household_id)
        .first()
    )
    referenced_docs = _fetch_referenced_documents(db, household_id)

    if not planning:
        return {"referencedDocuments": referenced_docs} if referenced_docs else {}

    return {
        "desiredIncomeYears": planning.income_years,
        "withdrawalRate10YearPercentage": (
            float(planning.withdrawal_rate) if planning.withdrawal_rate else None
        ),
        "financialGoals": planning.financial_goals,
        "incomeNeedTravel": (
            float(planning.income_need_travel)
            if planning.income_need_travel
            else None
        ),
        "otherGoalsAndNotes": planning.other_goals_notes,
        "explanation": planning.income_explanation,
        "wealthCoachNotes": planning.wealth_coach_notes,
        "comfortSpectrum": {
            "isOnFile": planning.comfort_spectrum_on_file or False,
        },
        "referencedDocuments": referenced_docs,
    }


def assemble_compass_payload(db: Session, meeting: Meeting) -> dict:
    household = (
        db.query(Household)
        .filter(Household.household_id == meeting.household_id)
        .first()
    )

    members = (
        db.query(HouseholdMember)
        .filter(HouseholdMember.household_id == meeting.household_id)
        .all()
    )
    person_ids = [m.person_id for m in members]

    persons = (
        db.query(Person).filter(Person.person_id.in_(person_ids)).all()
        if person_ids
        else []
    )
    assumptions_by_person = _fetch_assumptions_by_person(db, person_ids)

    net_worth = None
    if household and household.net_worth is not None:
        net_worth = {
            "amount": float(household.net_worth),
            "asOfDate": str(meeting.meeting_date),
        }

    # Build contactInfo from household data
    contact_info = None
    if household:
        contact_info = {
            "phone": household.primary_phone,
            "email": household.primary_email,
            "address": None,
            "clientSince": str(household.client_since) if household.client_since else None,
            "referralSource": household.referral_source,
        }
        # Build address string if any address fields exist
        if any([household.address_street, household.address_city, household.address_state, household.address_zip]):
            address_parts = [
                household.address_street,
                household.address_city,
                household.address_state,
                household.address_zip
            ]
            contact_info["address"] = ", ".join([p for p in address_parts if p])

    return {
        "meeting": _assemble_meeting_payload(meeting),
        "household": {
            "id": str(meeting.household_id),
            "clients": _assemble_clients_payload(persons, assumptions_by_person),
            "accounts": _assemble_accounts_payload(db, meeting.household_id),
            "estatePlan": _assemble_estate_plan_payload(assumptions_by_person),
            "incomeDepartment": _assemble_income_department_payload(
                db, meeting.household_id
            ),
            "netWorth": net_worth,
            "riskProfile": household.risk_tolerance if household else None,
            "primaryResidenceValue": (
                float(household.primary_residence_value)
                if household and household.primary_residence_value
                else None
            ),
            "contactInfo": contact_info,
            # Phase 2: Advisor and demographic fields
            "maritalStatus": household.marital_status if household else None,
            "gender": household.gender if household else None,
            "referredBy": household.referred_by if household else None,
            "servicingAdvisor": household.servicing_advisor if household else None,
            "writingAdvisor": household.writing_advisor if household else None,
        },
    }


def create_compass(
    db: Session, meeting: Meeting, created_by: UUID | None = None
) -> CompassSnapshot:
    payload = assemble_compass_payload(db, meeting)
    snapshot = CompassSnapshot(
        report_id=uuid4(),
        meeting_id=meeting.meeting_id,
        trigger_type="manual",
        status="draft",
        created_by=created_by,
        payload=payload,
    )
    db.add(snapshot)
    db.flush()
    return snapshot


def compass_exists_for_meeting(db: Session, meeting_id: UUID) -> bool:
    return (
        db.query(CompassSnapshot)
        .filter(CompassSnapshot.meeting_id == meeting_id)
        .first()
        is not None
    )


def get_compass_by_id(db: Session, report_id: UUID) -> CompassSnapshot:
    """Retrieve a compass snapshot by its report ID."""
    snapshot = (
        db.query(CompassSnapshot)
        .filter(CompassSnapshot.report_id == report_id)
        .first()
    )
    if snapshot is None:
        raise CompassNotFoundError(report_id)
    return snapshot


SECTION_MAPPING: dict[str, tuple[str, ...]] = {
    "meeting": ("meeting",),
    "household": ("household",),
    "clients": ("household", "clients"),
    "accounts": ("household", "accounts"),
    "estatePlan": ("household", "estatePlan"),
    "incomeDepartment": ("household", "incomeDepartment"),
    "meetingAgenda": ("meetingAgenda",),
    "lastMeetingRecap": ("lastMeetingRecap",),
}


def filter_payload_sections(
    payload: dict, sections: list[str] | None
) -> dict:
    """Filter payload to include only the requested sections.

    Top-level sections (meeting, household, meetingAgenda, lastMeetingRecap)
    are copied directly. Sub-household sections (clients, accounts, estatePlan,
    incomeDepartment) are merged into a single ``household`` wrapper dict.
    """
    if not sections:
        return dict(payload)

    filtered: dict = {}
    household_sub: dict = {}

    for section in sections:
        path = SECTION_MAPPING.get(section)
        if path is None:
            continue

        if len(path) == 1:
            top_key = path[0]
            if top_key in payload:
                filtered[top_key] = payload[top_key]
        else:
            top_key, sub_key = path
            source = payload.get(top_key, {})
            if sub_key in source:
                household_sub[sub_key] = source[sub_key]

    if household_sub:
        filtered["household"] = household_sub

    return filtered


def build_compass_response(
    snapshot: CompassSnapshot, sections: list[str] | None = None
) -> dict:
    """Build a compass response dict from a snapshot and optional sections filter."""
    payload = snapshot.payload or {}

    metadata: dict = {
        "id": str(snapshot.report_id),
        "status": snapshot.status,
        "createdAt": snapshot.created_at.isoformat() if snapshot.created_at else None,
        "updatedAt": snapshot.updated_at.isoformat() if snapshot.updated_at else None,
        "finalizedAt": (
            snapshot.finalized_at.isoformat() if snapshot.finalized_at else None
        ),
    }

    if sections:
        filtered = filter_payload_sections(payload, sections)
        metadata.update(filtered)
        return metadata

    # Include all fields from payload, not just predefined ones
    metadata.update(payload)
    return metadata


def list_compass_reports(
    db: Session,
    page: int,
    limit: int,
    household_id: UUID | None = None,
    client_id: UUID | None = None,
    status: str | None = None,
) -> tuple[list[CompassSummary], int]:
    """Retrieve paginated compass report summaries with optional filters.

    Args:
        db: Database session.
        page: Page number (1-indexed).
        limit: Items per page.
        household_id: Filter by household UUID.
        client_id: Filter by client person UUID.
        status: Filter by compass status (draft/finalized).

    Returns:
        Tuple of (list of CompassSummary, total count).
    """
    base_query = (
        select(
            CompassSnapshot.report_id.label("id"),
            CompassSnapshot.status,
            CompassSnapshot.created_at,
            Meeting.meeting_date,
            Household.name.label("household_name"),
        )
        .join(Meeting, CompassSnapshot.meeting_id == Meeting.meeting_id)
        .join(Household, Meeting.household_id == Household.household_id)
    )

    if household_id is not None:
        base_query = base_query.where(Meeting.household_id == household_id)

    if client_id is not None:
        base_query = base_query.join(
            HouseholdMember,
            Household.household_id == HouseholdMember.household_id,
        ).where(HouseholdMember.person_id == client_id)

    if status is not None:
        base_query = base_query.where(CompassSnapshot.status == status)

    count_query = base_query.with_only_columns(func.count()).order_by(None)
    total = db.execute(count_query).scalar() or 0

    offset = (page - 1) * limit
    paginated_query = (
        base_query.order_by(CompassSnapshot.created_at.desc())
        .offset(offset)
        .limit(limit)
    )

    rows = db.execute(paginated_query).all()
    summaries = [CompassSummary.model_validate(row) for row in rows]

    return summaries, total


def deep_diff_payload(old: dict, new: dict, prefix: str = "") -> list[dict]:
    """Recursively compare two dicts and return a list of changed fields."""
    if old is None or new is None:
        raise TypeError("Both old and new must be dicts, got None")

    changes: list[dict] = []
    all_keys = set(old) | set(new)

    for key in sorted(all_keys):
        field = f"{prefix}{key}" if not prefix else f"{prefix}.{key}"
        old_val = old.get(key)
        new_val = new.get(key)

        if isinstance(old_val, dict) and isinstance(new_val, dict):
            changes.extend(deep_diff_payload(old_val, new_val, field))
        elif old_val != new_val:
            changes.append({"field": field, "from": old_val, "to": new_val})

    return changes


def deep_merge_payload(base: dict, updates: dict) -> dict:
    """Recursively merge updates into base dict.

    Dicts are merged recursively. All other types (lists, scalars, None)
    replace the existing value entirely.
    """
    merged = dict(base)
    for key, value in updates.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge_payload(merged[key], value)
        else:
            merged[key] = value
    return merged


def update_compass(
    db: Session, report_id: UUID, sections: dict
) -> CompassSnapshot:
    """Update a draft compass snapshot with the provided sections.

    Args:
        db: Database session.
        report_id: The compass report UUID.
        sections: Dict of section updates (keys: meeting, household,
            lastMeetingRecap, meetingAgenda). Only non-None values are merged.

    Returns:
        The updated CompassSnapshot.

    Raises:
        ValueError: If no updateable sections are provided.
        CompassNotFoundError: If the compass does not exist.
        CompassFinalizedError: If the compass is finalized.
    """
    if not sections:
        raise ValueError("No updateable sections provided")

    snapshot = get_compass_by_id(db, report_id)

    if snapshot.status == "finalized":
        raise CompassFinalizedError(report_id)

    payload = snapshot.payload or {}
    snapshot.payload = deep_merge_payload(payload, sections)
    snapshot.updated_at = func.now()
    db.flush()
    return snapshot


def refresh_compass(db: Session, report_id: UUID) -> list[dict]:
    """Compare stored snapshot against fresh external data.

    Returns a list of changed fields without modifying the snapshot.
    """
    snapshot = get_compass_by_id(db, report_id)

    if snapshot.status == "finalized":
        raise CompassFinalizedError(report_id)

    meeting = get_activity_with_household(db, snapshot.meeting_id)
    fresh_payload = assemble_compass_payload(db, meeting)
    return deep_diff_payload(snapshot.payload, fresh_payload)
