"""Compass business logic for creating and managing compass reports."""

import logging
from uuid import UUID

from sqlalchemy.orm import Session

from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.accounts import Account
from src.db.models.external_data.household_members import HouseholdMember
from src.db.models.external_data.households import Household
from src.db.models.external_data.meetings import Meeting
from src.db.models.external_data.persons import Person
from src.schemas.compass import DataFetchResult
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

    clients = []
    if person_ids:
        persons = (
            db.query(Person).filter(Person.person_id.in_(person_ids)).all()
        )
        for person in persons:
            clients.append({
                "id": str(person.person_id),
                "firstName": person.first_name,
                "lastName": person.last_name,
                "dateOfBirth": str(person.dob) if person.dob else None,
                "isVulnerable": person.vulnerability_flag,
                "isTaxSensitive": person.tax_sensitive_udf,
            })

    accounts_rows = (
        db.query(Account)
        .filter(Account.household_id == meeting.household_id)
        .all()
    )
    accounts = []
    for acct in accounts_rows:
        accounts.append({
            "id": str(acct.account_id),
            "name": acct.name,
            "balance": float(acct.balance),
            "cumulativeDistributions": (
                float(acct.cumulative_distributions)
                if acct.cumulative_distributions
                else 0
            ),
            "beneficiaries": [],
        })

    net_worth = None
    if household and household.net_worth is not None:
        net_worth = {
            "amount": float(household.net_worth),
            "asOfDate": str(meeting.meeting_date),
        }

    return {
        "meeting": {
            "id": str(meeting.meeting_id),
            "date": str(meeting.meeting_date),
            "teamNotes": meeting.team_notes,
        },
        "household": {
            "id": str(meeting.household_id),
            "clients": clients,
            "accounts": accounts,
            "netWorth": net_worth,
            "riskProfile": household.risk_tolerance if household else None,
            "primaryResidenceValue": (
                float(household.primary_residence_value)
                if household and household.primary_residence_value
                else None
            ),
        },
    }


def compass_exists_for_meeting(db: Session, meeting_id: UUID) -> bool:
    return (
        db.query(CompassSnapshot)
        .filter(CompassSnapshot.meeting_id == meeting_id)
        .first()
        is not None
    )
