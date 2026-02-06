"""Compass endpoints for creating and retrieving compass reports."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import asyncio

from src.db.session import get_db
from src.schemas.compass import CreateCompassRequest
from src.services.compass import (
    ActivityHasNoHouseholdError,
    ActivityNotFoundError,
    CompassAlreadyExistsError,
    CompassNotFoundError,
    SECTION_MAPPING,
    build_compass_response,
    compass_exists_for_meeting,
    create_compass as create_compass_service,
    get_activity_with_household,
    get_compass_by_id,
)
from src.services.computed_fields_service import computed_fields_service
from src.services.excel_export_service import excel_export_service

router = APIRouter()

# In-memory storage for compass data (for demo purposes)
compass_storage = {}
# Map activity_id to compass_id for retrieval
activity_to_compass_map = {}


@router.post("/compass", status_code=201)
def create_compass(
    request: CreateCompassRequest,
    db: Session = Depends(get_db),
) -> dict:
    # For demo purposes, create a simple compass response
    # In production, this would integrate with the database
    import uuid
    from datetime import datetime
    
    # Check if compass already exists for this activity
    if request.activity_id in activity_to_compass_map:
        compass_id = activity_to_compass_map[request.activity_id]
        if compass_id in compass_storage:
            return compass_storage[compass_id]
    
    compass_id = str(uuid.uuid4())
    
    # Map activity to compass for future retrieval
    activity_to_compass_map[request.activity_id] = compass_id
    
    # Get household data from localStorage (passed via activity_id)
    # For now, return a mock compass creation response
    compass_data = {
        "id": compass_id,
        "activity_id": request.activity_id,
        "status": "created",
        "meeting": {
            "id": request.activity_id,
            "type": "Annual Review",
            "date": datetime.now().isoformat()
        },
        "household": {
            "id": request.activity_id.split('-')[0] if '-' in request.activity_id else request.activity_id,
            "name": "Household"
        },
        "createdAt": datetime.now().isoformat(),
        "updatedAt": datetime.now().isoformat(),
        "finalizedAt": None,
    }
    
    # Store the compass data
    compass_storage[compass_id] = compass_data
    
    return compass_data


@router.get("/compass/session/{session_id}")
def get_compass_by_session(session_id: str, activity_id: str = None) -> dict:
    """Get compass data by session ID (in-memory version for development)"""
    from datetime import datetime
    import logging
    
    logger = logging.getLogger(__name__)
    
    # If activity_id is provided, try to find by activity first
    if activity_id and activity_id in activity_to_compass_map:
        actual_compass_id = activity_to_compass_map[activity_id]
        if actual_compass_id in compass_storage:
            stored_data = compass_storage[actual_compass_id]
            logger.info(f"Retrieved compass {actual_compass_id} by activity {activity_id}")
            return stored_data
    
    if session_id in compass_storage:
        stored_data = compass_storage[session_id]
        logger.info(f"Retrieved compass {session_id} with keys: {list(stored_data.keys())[:10]}")
        # Check for specific fields
        if "client_name" in stored_data:
            logger.info(f"Found client_name: {stored_data['client_name']}")
        return stored_data
    
    logger.info(f"Compass {session_id} not found, creating new entry")
    # Create a new entry when not found
    compass_storage[session_id] = {
        "id": session_id,
        "status": "draft",
        "createdAt": datetime.now().isoformat(),
        "updatedAt": datetime.now().isoformat()
    }
    return compass_storage[session_id]


@router.get("/compass/by-activity/{activity_id}")
def get_compass_by_activity(activity_id: str) -> dict:
    """Get compass data by activity ID"""
    import logging
    logger = logging.getLogger(__name__)
    
    if activity_id in activity_to_compass_map:
        compass_id = activity_to_compass_map[activity_id]
        if compass_id in compass_storage:
            logger.info(f"Found compass {compass_id} for activity {activity_id}")
            return compass_storage[compass_id]
    
    logger.info(f"No compass found for activity {activity_id}")
    return {"error": "Compass not found for this activity", "activity_id": activity_id}


@router.post("/compass/{session_id}/calculate-fields")
async def calculate_compass_fields(session_id: str) -> dict:
    """Calculate computed fields for a compass document."""
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        # Get the current compass data
        if session_id not in compass_storage:
            return {"error": "Compass not found", "session_id": session_id}
        
        current_data = compass_storage[session_id]
        
        # Prepare household data for calculation
        household_data = {
            "client_name": current_data.get("client_name", ""),
            "meeting_attendees": current_data.get("meeting_attendees", []),
            "prepared_by": current_data.get("prepared_by", []),
            "comfort_spectrum": current_data.get("comfort_spectrum", ""),
            # Add more fields as needed for calculations
        }
        
        # Get the meeting/activity ID
        meeting_id = current_data.get("activity_id", session_id)
        
        # Call the computed fields service
        computed_values = await computed_fields_service.initialize_computed_fields(
            meeting_id=meeting_id,
            household_data=household_data
        )
        
        # Merge computed values into compass data
        if computed_values:
            compass_storage[session_id].update(computed_values)
            logger.info(f"Calculated {len(computed_values)} computed fields for compass {session_id}")
            
            return {
                "success": True,
                "message": f"Calculated {len(computed_values)} fields",
                "fields": list(computed_values.keys())
            }
        else:
            return {
                "success": False,
                "message": "No computed fields calculated"
            }
            
    except Exception as e:
        logger.error(f"Error calculating fields: {str(e)}")
        return {
            "error": "Failed to calculate fields",
            "details": str(e)
        }


@router.patch("/compass/{session_id}/fields")
def update_compass_fields(session_id: str, data: dict) -> dict:
    """Update individual fields in a compass document."""
    import logging
    logger = logging.getLogger(__name__)
    
    # If session_id doesn't exist, create new entry
    if session_id not in compass_storage:
        compass_storage[session_id] = {
            "id": session_id,
            "status": "draft",
            "createdAt": datetime.now().isoformat()
        }
    
    # Update with new data
    compass_storage[session_id].update(data)
    compass_storage[session_id]["updatedAt"] = datetime.now().isoformat()
    
    logger.info(f"Updated compass {session_id} with {len(data)} fields")
    return {"success": True, "updated_fields": len(data)}


@router.patch("/compass/{session_id}")
def update_compass(session_id: str, data: dict) -> dict:
    """Update a compass document."""
    import logging
    from datetime import datetime
    
    logger = logging.getLogger(__name__)
    
    # If session_id doesn't exist, create new entry
    if session_id not in compass_storage:
        compass_storage[session_id] = {
            "id": session_id,
            "status": "draft",
            "createdAt": datetime.now().isoformat()
        }
    
    # Update with new data
    compass_storage[session_id].update(data)
    compass_storage[session_id]["updatedAt"] = datetime.now().isoformat()
    
    # Log some specific fields for debugging
    for field in ["client_name", "last_meeting", "date_of_birth", "meeting_attendees", "prepared_by"]:
        if field in data:
            logger.info(f"Updated {field}: {data[field]}")
    
    logger.info(f"Updated compass {session_id} with {len(data)} fields")
    return {"success": True, "updated_fields": len(data)}


@router.get("/compass/{session_id}/export/excel")
async def export_compass_excel(session_id: str) -> dict:
    """Export a compass document to Excel format."""
    from fastapi.responses import StreamingResponse
    import io
    import logging
    
    logger = logging.getLogger(__name__)
    
    try:
        # Get the compass data
        if session_id not in compass_storage:
            return {"error": "Compass not found", "session_id": session_id}
        
        compass_data = compass_storage[session_id]
        
        # Generate Excel file
        excel_bytes = excel_export_service.generate_compass_excel(compass_data)
        
        # Create a streaming response
        output = io.BytesIO(excel_bytes)
        output.seek(0)
        
        filename = f"compass_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except Exception as e:
        logger.error(f"Error exporting Excel: {str(e)}")
        return {
            "error": "Failed to export Excel",
            "details": str(e)
        }


# ========== Database-backed endpoints from feat/1212831908084382-get-compass ==========

@router.get("/compass/{report_id}")
def get_compass(
    report_id: UUID,
    sections: str | None = Query(None),
    db: Session = Depends(get_db),
) -> dict:
    """Get compass data by report ID (database-backed version)"""
    parsed_sections = _parse_sections(sections)

    try:
        snapshot = get_compass_by_id(db, report_id)
    except CompassNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Compass not found") from exc
    return build_compass_response(snapshot, parsed_sections)


def _parse_sections(sections: str | None) -> list[str] | None:
    """Parse and validate the comma-separated sections query parameter."""
    if sections is None:
        return None

    names = [s.strip() for s in sections.split(",") if s.strip()]
    if not names:
        return None

    valid_names = set(SECTION_MAPPING.keys())
    invalid = [n for n in names if n not in valid_names]
    if invalid:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid section names: {', '.join(invalid)}",
        )
    return names