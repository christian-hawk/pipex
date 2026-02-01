"""Service layer for households data access."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.db.models.external_data.household_members import HouseholdMember
from src.db.models.external_data.households import Household
from src.db.models.external_data.persons import Person
from src.schemas.household import HouseholdSummary


def get_households(
    db: Session,
    page: int,
    limit: int,
    client_email: str | None = None,
    client_id: UUID | None = None,
) -> tuple[list[HouseholdSummary], int]:
    """Retrieve paginated households with optional filters.

    Args:
        db: Database session
        page: Page number (1-indexed)
        limit: Items per page
        client_email: Filter by client email address
        client_id: Filter by client UUID

    Returns:
        Tuple of (list of HouseholdSummary objects, total count)
    """
    base_query = select(Household)

    if client_email or client_id:
        base_query = base_query.join(
            HouseholdMember,
            Household.household_id == HouseholdMember.household_id,
        ).join(
            Person,
            HouseholdMember.person_id == Person.person_id,
        )

    if client_email:
        base_query = base_query.where(Person.email == client_email)

    if client_id:
        base_query = base_query.where(Person.person_id == client_id)

    base_query = base_query.distinct()

    count_query = select(func.count()).select_from(base_query.subquery())
    total = db.execute(count_query).scalar() or 0

    offset = (page - 1) * limit
    paginated_query = (
        base_query.order_by(Household.name.asc())
        .offset(offset)
        .limit(limit)
    )

    households_db = db.execute(paginated_query).scalars().all()

    households = []
    for household in households_db:
        client_names = _get_member_names(db, household.household_id)
        households.append(
            HouseholdSummary(
                id=str(household.household_id),
                name=household.name,
                client_names=client_names,
                net_worth=household.net_worth,
            )
        )

    return households, total


def _get_member_names(db: Session, household_id: UUID) -> list[str]:
    """Get list of member full names for a household.

    Args:
        db: Database session
        household_id: Household UUID

    Returns:
        List of full names (first_name + last_name) ordered by last_name
    """
    query = (
        select(Person.first_name, Person.last_name)
        .join(
            HouseholdMember,
            Person.person_id == HouseholdMember.person_id,
        )
        .where(HouseholdMember.household_id == household_id)
        .order_by(Person.last_name, Person.first_name)
    )

    results = db.execute(query).all()
    return [f"{row.first_name} {row.last_name}" for row in results]
