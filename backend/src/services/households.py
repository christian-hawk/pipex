"""Service layer for households data access."""

from uuid import UUID
import uuid
import logging

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.db.models.external_data.household_members import HouseholdMember
from src.db.models.external_data.households import Household
from src.db.models.external_data.persons import Person
from src.schemas.household import HouseholdSummary
from src.services.redtail_service import get_redtail_service
from src.services.orion_service import get_orion_service

logger = logging.getLogger(__name__)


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

    # Try to get data from Redtail, fallback to database if unavailable
    redtail_households = []
    try:
        redtail_households = get_redtail_service().get_households_from_redtail(email=client_email)
    except Exception as e:
        logger.warning(f"Redtail unavailable, using database: {e}")
        # Fallback to database
        return _get_households_from_db(db, page, limit, client_email, client_id)

    if not redtail_households:
        logger.info(f"No households found in Redtail, trying database")
        return _get_households_from_db(db, page, limit, client_email, client_id)
    
    logger.info(f"Found {len(redtail_households)} households from Redtail")
    
    # Apply client_id filter if provided
    if client_id:
        redtail_households = [h for h in redtail_households if h["id"] == str(client_id)]
    
    total = len(redtail_households)
    
    # Apply pagination
    offset = (page - 1) * limit
    paginated_households = redtail_households[offset:offset + limit]
    
    # Get Orion service for AUM data
    orion_service = get_orion_service()

    # Get Redtail service to fetch Orion IDs from UDF fields
    redtail_service = get_redtail_service()

    # Convert to HouseholdSummary objects and fetch AUM from Orion
    households = []
    for h in paginated_households:
        # Try to get AUM from Orion using Orion ID from Redtail UDF
        aum = 0

        # Get Redtail contact ID (this comes from the household data)
        redtail_contact_id = h.get("redtail_id") or h.get("contact_id") or h.get("id")
        logger.info(f"Processing household {h.get('name')} with contact ID {redtail_contact_id}")

        if redtail_contact_id:
            try:
                # Get Orion HH ID from Redtail UDF fields (field name is "Orion HH ID")
                logger.info(f"Fetching Orion HH ID from Redtail for contact {redtail_contact_id}")
                orion_key = redtail_service.get_orion_key_from_contact(
                    str(redtail_contact_id),
                    udf_field_name="Orion HH ID"
                )

                if orion_key:
                    logger.info(f"Found Orion HH ID {orion_key} for contact {redtail_contact_id}")

                    # Fetch AUM from Orion using the Orion client ID
                    try:
                        logger.info(f"Fetching AUM from Orion for client {orion_key}")
                        aum = orion_service.get_client_aum_by_id(orion_key)
                        logger.info(f"Successfully got AUM ${aum:,.2f} from Orion for client {orion_key}")
                    except Exception as e:
                        logger.warning(f"Failed to get AUM from Orion for client {orion_key}: {e}", exc_info=True)
                else:
                    logger.warning(f"No Orion HH ID found in UDF for contact {redtail_contact_id}")
            except Exception as e:
                logger.warning(f"Failed to get Orion Key from Redtail for contact {redtail_contact_id}: {e}", exc_info=True)

        households.append(
            HouseholdSummary(
                id=h["id"],
                name=h["name"],
                client_names=h["client_names"],
                net_worth=aum if aum else h.get("net_worth", 0),
                advisor=h.get("advisor", "TeammateAI")
            )
        )

    return households, total


def _get_households_from_db(
    db: Session,
    page: int,
    limit: int,
    client_email: str | None = None,
    client_id: UUID | None = None,
) -> tuple[list[HouseholdSummary], int]:
    """Get households from database when Redtail is unavailable.

    Args:
        db: Database session
        page: Page number (1-indexed)
        limit: Items per page
        client_email: Filter by client email address (if not found, returns all households)
        client_id: Filter by client UUID

    Returns:
        Tuple of (list of HouseholdSummary objects, total count)
    """
    query = select(Household)

    # Apply filters
    if client_id:
        query = query.join(HouseholdMember).where(HouseholdMember.person_id == client_id)
    elif client_email:
        # Check if email exists in persons table
        email_exists = db.execute(
            select(func.count()).select_from(Person).where(Person.email == client_email)
        ).scalar() > 0

        if email_exists:
            # Filter by email if it exists
            query = query.join(HouseholdMember).join(Person).where(Person.email == client_email)
        else:
            # If email doesn't exist (e.g., admin user), return all households
            logger.info(f"Email {client_email} not found in persons, returning all households")

    # Get total count
    total_query = select(func.count()).select_from(query.subquery())
    total = db.execute(total_query).scalar() or 0

    # Apply pagination
    offset = (page - 1) * limit
    query = query.order_by(Household.name).offset(offset).limit(limit)

    households_db = db.execute(query).scalars().all()

    # Convert to HouseholdSummary
    households = []
    for h in households_db:
        member_names = _get_member_names(db, h.household_id)
        households.append(
            HouseholdSummary(
                id=str(h.household_id),
                name=h.name,
                client_names=member_names,
                net_worth=float(h.net_worth) if h.net_worth else 0,
                advisor="TeammateAI"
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
