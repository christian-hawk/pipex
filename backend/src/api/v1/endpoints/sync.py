"""Direct data sync endpoint for GCP deployment (no Step Functions)."""

import logging
from typing import Dict, Any
from uuid import UUID
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from src.db.session import get_db
from src.services.redtail_service import get_redtail_service
from src.services.entity_resolver import resolve_person_from_redtail, resolve_household, resolve_meeting, link_member
from src.db.models.external_data.meetings import Meeting
from src.db.models.external_data.meeting_participants import MeetingParticipant

logger = logging.getLogger(__name__)
router = APIRouter()


class SyncResponse(BaseModel):
    status: str
    message: str
    meeting_id: str | None = None
    household_id: str | None = None


@router.post("/sync/activity/{activity_id}", response_model=SyncResponse)
def sync_activity_data(
    activity_id: str,
    db: Session = Depends(get_db),
) -> SyncResponse:
    """
    Sync activity data from Redtail to database.
    This replaces AWS Step Functions for GCP deployment.
    """
    try:
        logger.info(f"Syncing activity {activity_id} from Redtail")

        # Get Redtail service
        redtail = get_redtail_service()

        # Fetch activity details from Redtail
        activity = redtail.get_activity(activity_id)
        if not activity:
            raise HTTPException(
                status_code=404,
                detail=f"Activity {activity_id} not found in Redtail"
            )

        logger.info(f"Found activity in Redtail: {activity.get('description', 'No description')}")

        # Get contact information from activity
        contact_id = activity.get("contact_id")
        if not contact_id:
            # Try to get from contacts array
            contacts_list = activity.get("contacts", [])
            if contacts_list and len(contacts_list) > 0:
                contact_id = contacts_list[0].get("id")

        if not contact_id:
            raise HTTPException(
                status_code=400,
                detail="Activity has no associated contact"
            )

        # Fetch contact details
        contact = redtail.get_contact(str(contact_id))
        if not contact:
            raise HTTPException(
                status_code=404,
                detail=f"Contact {contact_id} not found in Redtail"
            )

        logger.info(f"Found contact: {contact.get('full_name', 'Unknown')}")

        # Create/update person from contact
        person = resolve_person_from_redtail(db, contact)

        # Create/update household
        household_name = contact.get("company_name") or f"{contact.get('last_name', '')} Household"
        household = resolve_household(
            db=db,
            redtail_id=str(contact_id),
            name=household_name,
            net_worth=0  # Will be updated from Orion
        )

        # Link person to household
        link_member(db, household.household_id, person.person_id, client_index=1)

        # Create/update meeting from activity
        meeting_date_str = activity.get("scheduled_for") or activity.get("created")
        try:
            if meeting_date_str and isinstance(meeting_date_str, str):
                meeting_date = datetime.fromisoformat(meeting_date_str.replace('Z', '+00:00'))
            else:
                meeting_date = datetime.now()
        except:
            meeting_date = datetime.now()

        meeting = resolve_meeting(
            db=db,
            external_event_id=activity_id,
            household_id=household.household_id,
            meeting_date=meeting_date.date(),
            subject=activity.get("description") or activity.get("subject", "Meeting"),
            notes=activity.get("notes", "")
        )

        # Link participant
        existing_participant = db.query(MeetingParticipant).filter(
            MeetingParticipant.meeting_id == meeting.meeting_id,
            MeetingParticipant.person_id == person.person_id
        ).first()

        if not existing_participant:
            participant = MeetingParticipant(
                meeting_id=meeting.meeting_id,
                person_id=person.person_id
            )
            db.add(participant)

        db.commit()

        logger.info(f"Successfully synced activity {activity_id} - Meeting ID: {meeting.meeting_id}, Household ID: {household.household_id}")

        return SyncResponse(
            status="success",
            message="Activity data synced successfully",
            meeting_id=str(meeting.meeting_id),
            household_id=str(household.household_id),
        )

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to sync activity {activity_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to sync activity data: {str(e)}"
        )
