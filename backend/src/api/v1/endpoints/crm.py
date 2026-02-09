"""CRM endpoints for Redtail integration"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import requests
import base64
import logging
from datetime import datetime

from src.services.redtail_service import RedtailService

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/crm/activities/{activity_id}")
async def validate_activity(activity_id: str) -> Dict[str, Any]:
    """
    Validate if an activity exists in Redtail by fetching it directly.
    This endpoint allows users to manually enter activity IDs that we can't see in lists.
    """
    try:
        # Initialize Redtail service
        redtail = RedtailService()
        
        # Try to fetch the activity directly from Redtail
        url = f"{redtail.base_url}/activities/{activity_id}"
        
        # Add include header for more data
        headers_with_include = dict(redtail.headers)
        headers_with_include["include"] = "attendees,linked_contacts,activity_associations"
        
        response = requests.get(url, headers=headers_with_include, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            activity = data.get("activity", data)
            
            # Extract key information
            result = {
                "exists": True,
                "activity": {
                    "id": activity.get("id"),
                    "subject": activity.get("subject"),
                    "start_date": activity.get("start_date"),
                    "location": activity.get("location"),
                    "description": activity.get("description", "")[:200],  # Truncate long descriptions
                    "linked_contacts": [
                        {
                            "contact_id": lc.get("contact_id"),
                            "full_name": lc.get("full_name")
                        }
                        for lc in activity.get("linked_contacts", [])
                    ],
                    "attendees": [
                        att.get("name") for att in activity.get("attendees", [])
                    ]
                }
            }
            
            logger.info(f"Successfully validated activity {activity_id}")
            return result
            
        elif response.status_code == 404:
            logger.warning(f"Activity {activity_id} not found in Redtail")
            return {
                "exists": False,
                "message": f"Activity {activity_id} not found in Redtail"
            }
        else:
            logger.error(f"Error fetching activity {activity_id}: {response.status_code}")
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Error fetching activity from Redtail: {response.text[:200]}"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error validating activity {activity_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to validate activity: {str(e)}"
        )


@router.get("/crm/activities/{activity_id}/compass-data")
async def get_activity_compass_data(activity_id: str) -> Dict[str, Any]:
    """
    Get activity details formatted for Compass creation.
    This fetches the activity and formats it for use in Compass generation.
    """
    try:
        # First validate the activity exists
        validation_result = await validate_activity(activity_id)
        
        if not validation_result.get("exists"):
            raise HTTPException(
                status_code=404,
                detail=f"Activity {activity_id} not found in Redtail"
            )
        
        activity = validation_result.get("activity", {})
        
        # Format for Compass creation
        compass_data = {
            "activityId": str(activity.get("id")),
            "meetingDate": activity.get("start_date"),
            "subject": activity.get("subject"),
            "linkedContacts": activity.get("linked_contacts", []),
            "attendees": activity.get("attendees", []),
            "canCreateCompass": True  # Since we validated it exists
        }
        
        return compass_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting compass data for activity {activity_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get compass data: {str(e)}"
        )