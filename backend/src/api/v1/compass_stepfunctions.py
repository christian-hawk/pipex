"""FastAPI router for Compass Step Functions integration.

This bridges the UI to our local Step Functions implementation.
Runs Lambda handlers directly, then persists results to PostgreSQL.
"""

import logging
import sys
import os
import uuid
import asyncio
from datetime import datetime
from typing import Optional, Dict, Any

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel

from src.db.session import SessionLocal
from src.services.entity_resolver import persist_extraction_results

logger = logging.getLogger(__name__)

# Add step functions path - use relative path from backend directory
BACKEND_PATH = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
STEP_FUNCTIONS_PATH = os.path.join(BACKEND_PATH, "step-functions")
if STEP_FUNCTIONS_PATH not in sys.path:
    sys.path.insert(0, STEP_FUNCTIONS_PATH)

os.environ.setdefault('USE_MOCK_DATA', 'false')
os.environ.setdefault('LOG_LEVEL', 'INFO')

router = APIRouter(prefix="/compass-pipeline", tags=["compass-pipeline"])

# In-memory execution tracking (replaced by DB snapshot on completion)
execution_store: dict[str, dict] = {}


class CompassRequest(BaseModel):
    client_email: Optional[str] = None
    client_id: Optional[str] = None
    orion_key: Optional[str] = None
    meeting_id: Optional[str] = None
    trigger_type: str = "api"
    skip_orion: bool = False
    store_data: bool = True


class CompassResponse(BaseModel):
    execution_id: str
    status: str
    message: str
    started_at: str


class ExecutionStatus(BaseModel):
    execution_id: str
    status: str
    started_at: str
    completed_at: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    report_id: Optional[str] = None


class MockContext:
    """Mock Lambda context for local execution."""
    def __init__(self):
        self.aws_request_id = f"local-{uuid.uuid4().hex[:8]}"


async def run_step_functions_locally(execution_id: str, request: CompassRequest):
    """Run the Step Functions flow locally by calling Lambda handlers directly,
    then persist extraction results to PostgreSQL."""
    try:
        from functions.extract_redtail.handler import lambda_handler as redtail_handler
        from functions.extract_orion.handler import lambda_handler as orion_handler
        from functions.consolidate_data.handler import lambda_handler as consolidate_handler
        from functions.calculate_rmd.handler import lambda_handler as rmd_handler

        context = MockContext()
        execution_store[execution_id]['status'] = 'RUNNING'

        # Step 1 & 2: Extract Redtail + Orion in parallel
        redtail_event = {
            "client_email": request.client_email,
            "client_id": request.client_id,
        }
        orion_event = {
            "orion_key": request.orion_key or request.client_id or "GP-001",
            "skip_orion": request.skip_orion,
        }

        redtail_result, orion_result = await asyncio.gather(
            asyncio.to_thread(redtail_handler, redtail_event, context),
            asyncio.to_thread(orion_handler, orion_event, context),
        )

        # Step 3: Consolidate
        consolidate_event = {
            "extractionResults": [
                {"redtail": redtail_result},
                {"orion": orion_result},
            ],
            "meeting_id": request.meeting_id or execution_id,
            "trigger_type": request.trigger_type,
        }
        consolidation_result = await asyncio.to_thread(consolidate_handler, consolidate_event, context)

        # Step 4: Calculate RMD (if applicable)
        rmd_result = None
        consolidated_data = consolidation_result.get('consolidatedData', {})
        if consolidated_data.get('portfolio', {}).get('qualified_balance', 0) > 0:
            rmd_event = {
                "calculations_input": consolidated_data.get('calculations_input', {}),
            }
            rmd_result = await asyncio.to_thread(rmd_handler, rmd_event, context)

        # Step 5: Persist to PostgreSQL
        report_id = None
        if request.store_data:
            db = SessionLocal()
            try:
                redtail_contact_id = redtail_result.get("contact_id")
                # Ensure contact_id is string to match database VARCHAR type
                if redtail_contact_id is not None:
                    redtail_contact_id = str(redtail_contact_id)
                snapshot = persist_extraction_results(
                    db=db,
                    consolidated_data=consolidated_data,
                    redtail_contact_id=redtail_contact_id,
                    meeting_id_str=request.meeting_id or execution_id,
                    rmd_calculations=rmd_result.get("rmd_calculations") if rmd_result else None,
                )
                report_id = str(snapshot.report_id)
                logger.info("Pipeline persisted: report_id=%s", report_id)
            except Exception as db_err:
                logger.error("DB persistence failed: %s", db_err, exc_info=True)
                db.rollback()
            finally:
                db.close()

        # Build final output
        final_output = {
            "statusCode": 200,
            "message": "Compass data extraction completed successfully",
            "report_id": report_id,
            "meeting_id": request.meeting_id or execution_id,
            "extraction_timestamp": datetime.utcnow().isoformat(),
            "demographics": consolidated_data.get('demographics', {}),
            "portfolio": consolidated_data.get('portfolio', {}),
            "accounts": consolidated_data.get('accounts', []),
            "calculations": rmd_result.get('rmd_calculations', {}) if rmd_result else None,
            "metadata": {
                "sources": consolidation_result.get('sources', {}),
                "field_count": consolidation_result.get('field_count', 0),
                "execution_id": execution_id,
            },
        }

        execution_store[execution_id].update({
            'status': 'SUCCEEDED',
            'completed_at': datetime.utcnow().isoformat(),
            'result': final_output,
            'report_id': report_id,
        })

    except Exception as e:
        execution_store[execution_id].update({
            'status': 'FAILED',
            'completed_at': datetime.utcnow().isoformat(),
            'error': str(e),
        })
        logger.error("Step Functions execution failed: %s", e, exc_info=True)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.post("/create", response_model=CompassResponse)
async def create_compass(request: CompassRequest, background_tasks: BackgroundTasks):
    """Trigger a new Compass extraction pipeline."""
    if not request.client_email and not request.client_id:
        raise HTTPException(status_code=400, detail="Either client_email or client_id is required")

    execution_id = f"compass-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

    execution_store[execution_id] = {
        "execution_id": execution_id,
        "status": "PENDING",
        "started_at": datetime.utcnow().isoformat(),
        "completed_at": None,
        "result": None,
        "error": None,
        "report_id": None,
        "request": request.model_dump(),
    }

    background_tasks.add_task(run_step_functions_locally, execution_id, request)

    return CompassResponse(
        execution_id=execution_id,
        status="ACCEPTED",
        message="Compass extraction started",
        started_at=execution_store[execution_id]['started_at'],
    )


@router.get("/status/{execution_id}", response_model=ExecutionStatus)
async def get_execution_status(execution_id: str):
    """Get the status of a Compass pipeline execution."""
    if execution_id not in execution_store:
        raise HTTPException(status_code=404, detail=f"Execution {execution_id} not found")

    ex = execution_store[execution_id]
    return ExecutionStatus(
        execution_id=execution_id,
        status=ex['status'],
        started_at=ex['started_at'],
        completed_at=ex.get('completed_at'),
        result=ex.get('result'),
        error=ex.get('error'),
        report_id=ex.get('report_id'),
    )


@router.get("/{session_id}")
async def get_compass(session_id: str):
    """Get Compass data by session/execution ID (UI-compatible)."""
    if session_id not in execution_store:
        for exec_id in execution_store:
            if session_id in exec_id or exec_id in session_id:
                session_id = exec_id
                break
        else:
            raise HTTPException(status_code=404, detail=f"Compass session {session_id} not found")

    ex = execution_store[session_id]

    if ex['status'] == 'SUCCEEDED' and ex['result']:
        return ex['result']
    elif ex['status'] == 'RUNNING':
        return {"status": "processing", "message": "Compass extraction in progress"}
    elif ex['status'] == 'FAILED':
        return {"status": "error", "error": ex.get('error', 'Unknown error occurred')}
    else:
        return {"status": ex['status'], "message": "Compass data not yet available"}


@router.post("")
async def create_compass_legacy(data: Dict[str, Any], background_tasks: BackgroundTasks):
    """Legacy endpoint for backward compatibility with existing UI."""
    request = CompassRequest(
        client_id=data.get('clientId') or data.get('client_id'),
        client_email=data.get('clientEmail') or data.get('client_email'),
        meeting_id=data.get('activityId') or data.get('meeting_id'),
        skip_orion=True,
    )
    return await create_compass(request, background_tasks)
