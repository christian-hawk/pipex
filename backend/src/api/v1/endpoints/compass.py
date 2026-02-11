"""Compass endpoints for creating and retrieving compass reports."""

import logging
from datetime import datetime
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import asyncio

from src.db.session import get_db
from src.schemas.compass import CompassListResponse, CompassUpdate, CreateCompassRequest
from src.schemas.common import PaginationMeta
from src.schemas.compass import RefreshResponse
from src.services.compass import (
    ActivityHasNoHouseholdError,
    ActivityNotFoundError,
    CompassAlreadyExistsError,
    CompassFinalizedError,
    CompassNotFoundError,
    SECTION_MAPPING,
    build_compass_response,
    compass_exists_for_meeting,
    create_compass as create_compass_service,
    get_activity_with_household,
    get_compass_by_id,
    list_compass_reports,
    refresh_compass,
    update_compass,
)
from src.db.models.compass.snapshots import CompassSnapshot
from src.services.computed_fields_service import computed_fields_service
from src.services.excel_export_service import excel_export_service
from src.services.word_export_service import word_export_service

logger = logging.getLogger(__name__)
router = APIRouter()

# Legacy in-memory storage removed - now using database persistence


@router.post("/compass", status_code=201)
def create_compass(
    request: CreateCompassRequest,
    db: Session = Depends(get_db),
) -> dict:
    """Create a new compass report for an activity/meeting."""
    from src.db.models.external_data.meetings import Meeting

    try:
        # Try to parse as UUID first
        meeting_id: UUID | None = None
        try:
            meeting_id = UUID(request.activity_id)
        except ValueError:
            pass

        # If valid UUID, look up by meeting_id directly
        if meeting_id:
            if compass_exists_for_meeting(db, meeting_id):
                existing = db.query(CompassSnapshot).filter(
                    CompassSnapshot.meeting_id == meeting_id
                ).first()
                if existing:
                    return build_compass_response(existing)

            meeting = get_activity_with_household(db, meeting_id)
            snapshot = create_compass_service(db, meeting)
            db.commit()
            return build_compass_response(snapshot)

        # Not a UUID — look up meeting by external_event_id
        meeting = db.query(Meeting).filter(
            Meeting.external_event_id == request.activity_id
        ).order_by(Meeting.meeting_date.desc()).first()

        if meeting:
            existing = db.query(CompassSnapshot).filter(
                CompassSnapshot.meeting_id == meeting.meeting_id
            ).first()
            if existing:
                return build_compass_response(existing)

            snapshot = create_compass_service(db, meeting)
            db.commit()
            return build_compass_response(snapshot)

        raise HTTPException(
            status_code=404,
            detail=f"No meeting found for activity: {request.activity_id}",
        )

    except HTTPException:
        raise
    except ActivityNotFoundError:
        raise HTTPException(status_code=404, detail="Activity not found")
    except ActivityHasNoHouseholdError:
        raise HTTPException(status_code=400, detail="Activity has no household")
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating compass: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/compass/session/{session_id}")
def get_compass_by_session(
    session_id: str,
    activity_id: str = None,
    db: Session = Depends(get_db),
) -> dict:
    """Get compass data by session ID (redirects to database-backed endpoint)."""
    try:
        # Try to parse session_id as UUID (report_id)
        report_id = UUID(session_id)
        snapshot = get_compass_by_id(db, report_id)
        return build_compass_response(snapshot)
    except (ValueError, CompassNotFoundError):
        # If not a UUID or not found, try to find by meeting_id
        if activity_id:
            try:
                meeting_id = UUID(activity_id)
                snapshot = db.query(CompassSnapshot).filter(
                    CompassSnapshot.meeting_id == meeting_id
                ).first()
                if snapshot:
                    return build_compass_response(snapshot)
            except ValueError:
                pass
        
        # Return empty draft for compatibility
        return {
            "id": session_id,
            "status": "draft",
            "createdAt": datetime.now().isoformat(),
            "updatedAt": datetime.now().isoformat()
        }


@router.get("/compass/by-activity/{activity_id}")
def get_compass_by_activity(
    activity_id: str,
    db: Session = Depends(get_db),
) -> dict:
    """Get compass data by activity/meeting ID (supports UUID or external_event_id)."""
    from src.db.models.external_data.meetings import Meeting

    # Try UUID lookup first
    try:
        meeting_id = UUID(activity_id)
        snapshot = db.query(CompassSnapshot).filter(
            CompassSnapshot.meeting_id == meeting_id
        ).first()
        if snapshot:
            logger.info(f"Found compass {snapshot.report_id} for activity {activity_id}")
            return build_compass_response(snapshot)
    except ValueError:
        pass

    # Fall back to external_event_id lookup
    meeting = db.query(Meeting).filter(
        Meeting.external_event_id == activity_id
    ).order_by(Meeting.meeting_date.desc()).first()

    if meeting:
        snapshot = db.query(CompassSnapshot).filter(
            CompassSnapshot.meeting_id == meeting.meeting_id
        ).first()
        if snapshot:
            logger.info(f"Found compass {snapshot.report_id} via external_event_id {activity_id}")
            return build_compass_response(snapshot)

    logger.info(f"No compass found for activity {activity_id}")
    return {"error": "Compass not found for this activity", "activity_id": activity_id}


@router.post("/compass/{session_id}/calculate-fields")
async def calculate_compass_fields(
    session_id: str,
    db: Session = Depends(get_db),
) -> dict:
    """Calculate computed fields for a compass document."""
    try:
        # Try to find compass by report_id
        report_id = UUID(session_id)
        snapshot = db.query(CompassSnapshot).filter(
            CompassSnapshot.report_id == report_id
        ).first()
        
        if not snapshot:
            return {"error": "Compass not found", "session_id": session_id}
        
        # Get current data from payload
        current_data = snapshot.payload or {}
        
        # Pass all current data for calculation
        # The calculator will use whatever fields it needs
        
        # Call the computed fields service with all compass data
        computed_values = await computed_fields_service.initialize_computed_fields(
            meeting_id=snapshot.meeting_id,
            household_data=current_data  # Pass all data
        )
        
        # Merge computed values into compass data
        if computed_values:
            # For JSONB columns, we need to create a new dict to trigger change detection
            updated_payload = dict(snapshot.payload) if snapshot.payload else {}
            updated_payload.update(computed_values)
            snapshot.payload = updated_payload
            
            snapshot.updated_at = datetime.now()
            db.commit()
            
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
            
    except ValueError:
        return {"error": "Invalid session ID format", "session_id": session_id}
    except Exception as e:
        db.rollback()
        logger.error(f"Error calculating fields: {str(e)}")
        return {
            "error": "Failed to calculate fields",
            "details": str(e)
        }


@router.patch("/compass/{session_id}/fields")
def update_compass_fields(
    session_id: str,
    data: dict,
    db: Session = Depends(get_db),
) -> dict:
    """Update individual fields in a compass document by report_id or activity_id."""
    from src.db.models.external_data.meetings import Meeting

    snapshot = None

    try:
        # Try to parse as UUID first (report_id)
        report_id = UUID(session_id)
        snapshot = db.query(CompassSnapshot).filter(
            CompassSnapshot.report_id == report_id
        ).first()

        if snapshot:
            logger.info(f"Found compass by report_id: {session_id}")
    except ValueError:
        # Not a UUID - try to look up by activity ID (external_event_id)
        logger.info(f"session_id {session_id} is not a UUID, trying activity ID lookup")

        # Try as meeting_id first (if it happens to be a UUID string)
        try:
            meeting_id = UUID(session_id)
            snapshot = db.query(CompassSnapshot).filter(
                CompassSnapshot.meeting_id == meeting_id
            ).first()
            if snapshot:
                logger.info(f"Found compass by meeting_id: {session_id}")
        except ValueError:
            pass

        # Fall back to external_event_id lookup
        if not snapshot:
            meeting = db.query(Meeting).filter(
                Meeting.external_event_id == session_id
            ).order_by(Meeting.meeting_date.desc()).first()

            if meeting:
                snapshot = db.query(CompassSnapshot).filter(
                    CompassSnapshot.meeting_id == meeting.meeting_id
                ).first()
                if snapshot:
                    logger.info(f"Found compass via external_event_id: {session_id}")

    if snapshot:
        try:
            # Update payload with new data
            # For JSONB columns, we need to create a new dict to trigger change detection
            updated_payload = dict(snapshot.payload) if snapshot.payload else {}
            updated_payload.update(data)
            snapshot.payload = updated_payload

            snapshot.updated_at = datetime.now()
            db.commit()

            logger.info(f"Updated compass {session_id} with {len(data)} fields")
            return {"success": True, "updated_fields": len(data)}
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating compass fields: {str(e)}")
            return {"error": str(e)}

    return {"error": "Compass not found", "session_id": session_id}


@router.patch("/compass/{session_id}")
def update_compass(
    session_id: str,
    data: dict,
    db: Session = Depends(get_db),
) -> dict:
    """Update a compass document by report_id or activity_id."""
    from src.db.models.external_data.meetings import Meeting

    snapshot = None

    try:
        # Try to parse as UUID first (report_id)
        report_id = UUID(session_id)
        snapshot = db.query(CompassSnapshot).filter(
            CompassSnapshot.report_id == report_id
        ).first()

        if snapshot:
            logger.info(f"Found compass by report_id: {session_id}")
    except ValueError:
        # Not a UUID - try to look up by activity ID (external_event_id)
        logger.info(f"session_id {session_id} is not a UUID, trying activity ID lookup")

        # Try as meeting_id first (if it happens to be a UUID string)
        try:
            meeting_id = UUID(session_id)
            snapshot = db.query(CompassSnapshot).filter(
                CompassSnapshot.meeting_id == meeting_id
            ).first()
            if snapshot:
                logger.info(f"Found compass by meeting_id: {session_id}")
        except ValueError:
            pass

        # Fall back to external_event_id lookup
        if not snapshot:
            meeting = db.query(Meeting).filter(
                Meeting.external_event_id == session_id
            ).order_by(Meeting.meeting_date.desc()).first()

            if meeting:
                snapshot = db.query(CompassSnapshot).filter(
                    CompassSnapshot.meeting_id == meeting.meeting_id
                ).first()
                if snapshot:
                    logger.info(f"Found compass via external_event_id: {session_id}")

    if snapshot:
        try:
            # Update payload with new data
            # For JSONB columns, we need to create a new dict to trigger change detection
            updated_payload = dict(snapshot.payload) if snapshot.payload else {}
            updated_payload.update(data)
            snapshot.payload = updated_payload

            snapshot.updated_at = datetime.now()
            db.commit()

            # Log some specific fields for debugging
            for field in ["client_name", "last_meeting", "date_of_birth", "meeting_attendees", "prepared_by"]:
                if field in data:
                    logger.info(f"Updated {field}: {data[field]}")

            logger.info(f"Updated compass {session_id} with {len(data)} fields")
            return {"success": True, "updated_fields": len(data)}
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating compass: {str(e)}")
            return {"error": str(e)}

    return {"error": "Compass not found", "session_id": session_id}


@router.get("/compass/{session_id}/export/excel")
async def export_compass_excel(
    session_id: str,
    db: Session = Depends(get_db),
):
    """Export a compass document to Excel format."""
    from fastapi.responses import StreamingResponse
    from fastapi import HTTPException
    from src.db.models.external_data.meetings import Meeting
    import io

    snapshot = None

    try:
        # Try to find compass by report_id (UUID)
        report_id = UUID(session_id)
        snapshot = db.query(CompassSnapshot).filter(
            CompassSnapshot.report_id == report_id
        ).first()
    except ValueError:
        # session_id is not a UUID, might be a meeting_id or external_event_id
        try:
            # Try as UUID meeting_id
            meeting_id = UUID(session_id)
            snapshot = db.query(CompassSnapshot).filter(
                CompassSnapshot.meeting_id == meeting_id
            ).order_by(CompassSnapshot.updated_at.desc()).first()
        except ValueError:
            # Not a UUID - try as external_event_id
            meeting = db.query(Meeting).filter(
                Meeting.external_event_id == session_id
            ).order_by(Meeting.meeting_date.desc()).first()

            if meeting:
                snapshot = db.query(CompassSnapshot).filter(
                    CompassSnapshot.meeting_id == meeting.meeting_id
                ).order_by(CompassSnapshot.updated_at.desc()).first()

    if not snapshot:
        raise HTTPException(
            status_code=404,
            detail=f"No compass found for session {session_id}. Please save the compass before exporting."
        )

    # Get compass data from snapshot
    compass_data = snapshot.payload or {}
    compass_data["id"] = str(snapshot.report_id)
    compass_data["status"] = snapshot.status
    compass_data["createdAt"] = snapshot.created_at.isoformat() if snapshot.created_at else None
    compass_data["updatedAt"] = snapshot.updated_at.isoformat() if snapshot.updated_at else None

    # Generate Excel file
    try:
        excel_bytes = excel_export_service.generate_compass_excel(compass_data)
    except Exception as e:
        logger.error(f"Error generating Excel: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate Excel: {str(e)}")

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


@router.get("/compass/{session_id}/export/word")
async def export_compass_word(
    session_id: str,
    db: Session = Depends(get_db),
):
    """Export a compass document to Word format."""
    from fastapi.responses import StreamingResponse
    from fastapi import HTTPException
    from src.db.models.external_data.meetings import Meeting
    import io

    snapshot = None

    try:
        # Try to find compass by report_id (UUID)
        report_id = UUID(session_id)
        snapshot = db.query(CompassSnapshot).filter(
            CompassSnapshot.report_id == report_id
        ).first()
    except ValueError:
        # session_id is not a UUID, might be a meeting_id or external_event_id
        try:
            meeting_id = UUID(session_id)
            snapshot = db.query(CompassSnapshot).filter(
                CompassSnapshot.meeting_id == meeting_id
            ).order_by(CompassSnapshot.updated_at.desc()).first()
        except ValueError:
            # Not a UUID - try as external_event_id
            meeting = db.query(Meeting).filter(
                Meeting.external_event_id == session_id
            ).order_by(Meeting.meeting_date.desc()).first()

            if meeting:
                snapshot = db.query(CompassSnapshot).filter(
                    CompassSnapshot.meeting_id == meeting.meeting_id
                ).order_by(CompassSnapshot.updated_at.desc()).first()

    if not snapshot:
        raise HTTPException(
            status_code=404,
            detail=f"No compass found for session {session_id}. Please save the compass before exporting."
        )

    # Get compass data from snapshot
    compass_data = snapshot.payload or {}
    compass_data["id"] = str(snapshot.report_id)
    compass_data["status"] = snapshot.status
    compass_data["createdAt"] = snapshot.created_at.isoformat() if snapshot.created_at else None
    compass_data["updatedAt"] = snapshot.updated_at.isoformat() if snapshot.updated_at else None

    # Generate Word file
    try:
        word_bytes = word_export_service.generate_compass_word(compass_data)
    except Exception as e:
        logger.error(f"Error generating Word: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate Word: {str(e)}")

    # Create a streaming response
    output = io.BytesIO(word_bytes)
    output.seek(0)

    filename = f"compass_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )


@router.get("/compass/{session_id}/export/both")
async def export_compass_both(
    session_id: str,
    db: Session = Depends(get_db),
):
    """Export a compass document to both Word and Excel formats as a ZIP file."""
    from fastapi.responses import StreamingResponse
    from fastapi import HTTPException
    from src.db.models.external_data.meetings import Meeting
    import io
    import zipfile

    snapshot = None

    try:
        # Try to find compass by report_id (UUID)
        report_id = UUID(session_id)
        snapshot = db.query(CompassSnapshot).filter(
            CompassSnapshot.report_id == report_id
        ).first()
    except ValueError:
        # session_id is not a UUID, might be a meeting_id or external_event_id
        try:
            meeting_id = UUID(session_id)
            snapshot = db.query(CompassSnapshot).filter(
                CompassSnapshot.meeting_id == meeting_id
            ).order_by(CompassSnapshot.updated_at.desc()).first()
        except ValueError:
            # Not a UUID - try as external_event_id
            meeting = db.query(Meeting).filter(
                Meeting.external_event_id == session_id
            ).order_by(Meeting.meeting_date.desc()).first()

            if meeting:
                snapshot = db.query(CompassSnapshot).filter(
                    CompassSnapshot.meeting_id == meeting.meeting_id
                ).order_by(CompassSnapshot.updated_at.desc()).first()

    if not snapshot:
        raise HTTPException(
            status_code=404,
            detail=f"No compass found for session {session_id}. Please save the compass before exporting."
        )

    # Get compass data from snapshot
    compass_data = snapshot.payload or {}
    compass_data["id"] = str(snapshot.report_id)
    compass_data["status"] = snapshot.status
    compass_data["createdAt"] = snapshot.created_at.isoformat() if snapshot.created_at else None
    compass_data["updatedAt"] = snapshot.updated_at.isoformat() if snapshot.updated_at else None

    # Generate both files
    try:
        word_bytes = word_export_service.generate_compass_word(compass_data)
        excel_bytes = excel_export_service.generate_compass_excel(compass_data)
    except Exception as e:
        logger.error(f"Error generating export files: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate export files: {str(e)}")

    # Create ZIP file
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        # Add Word file
        zip_file.writestr(
            f"compass_{session_id}_{timestamp}.docx",
            word_bytes
        )

        # Add Excel file
        zip_file.writestr(
            f"compass_{session_id}_{timestamp}.xlsx",
            excel_bytes
        )

    zip_buffer.seek(0)

    filename = f"compass_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"

    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )


# ========== Additional endpoints ==========

@router.get("/compass")
def list_compass(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    household_id: UUID | None = Query(None),
    client_id: UUID | None = Query(None),
    status: Literal["draft", "finalized"] | None = Query(None),
    db: Session = Depends(get_db),
) -> CompassListResponse:
    summaries, total = list_compass_reports(
        db,
        page=page,
        limit=limit,
        household_id=household_id,
        client_id=client_id,
        status=status,
    )
    total_pages = (total + limit - 1) // limit if total > 0 else 0
    pagination = PaginationMeta(
        page=page, limit=limit, total=total, total_pages=total_pages
    )
    return CompassListResponse(data=summaries, pagination=pagination)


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


@router.patch("/compass/{report_id}")
def update_compass_endpoint(
    report_id: UUID,
    body: CompassUpdate,
    db: Session = Depends(get_db),
) -> dict:
    sections = body.model_dump(exclude_unset=True, by_alias=True)

    try:
        snapshot = update_compass(db, report_id, sections)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except CompassFinalizedError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except CompassNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return build_compass_response(snapshot)


@router.post("/compass/{report_id}/refresh")
def refresh_compass_endpoint(
    report_id: UUID,
    db: Session = Depends(get_db),
) -> dict:
    try:
        changes = refresh_compass(db, report_id)
    except CompassFinalizedError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except CompassNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    response = RefreshResponse(changed_fields=changes)
    return response.model_dump(by_alias=True)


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