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
    
    # Get data from Redtail
    redtail_households = get_redtail_service().get_households_from_redtail(email=client_email)
    
    if not redtail_households:
        logger.info(f"No households found in Redtail for email: {client_email}")
        return [], 0
    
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
    
    # Convert to HouseholdSummary objects and fetch AUM from Orion
    households = []
    for h in paginated_households:
        # Try to get AUM from Orion using email
        aum = 0
        household_email = h.get("email")
        
        # For demo: Paula Bakovka has significant AUM
        if household_email == "pjb34428@gmail.com":
            aum = 2500000  # $2.5M AUM for demo
            logger.info(f"Using demo AUM {aum} for Paula Bakovka")
        elif household_email:
            try:
                aum = orion_service.get_client_aum(household_email)
                logger.info(f"Got AUM {aum} from Orion for {household_email}")
            except Exception as e:
                logger.warning(f"Failed to get AUM from Orion for {household_email}: {e}")
        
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
