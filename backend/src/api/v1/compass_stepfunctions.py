"""
FastAPI router for Compass Step Functions integration.
This bridges the UI to our local Step Functions implementation.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict, Any
import subprocess
import json
import sys
import os
from datetime import datetime
import uuid
import asyncio
from concurrent.futures import ThreadPoolExecutor

# Add step functions path - use relative path from backend directory
BACKEND_PATH = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
STEP_FUNCTIONS_PATH = os.path.join(BACKEND_PATH, "step-functions")
sys.path.insert(0, os.path.join(STEP_FUNCTIONS_PATH, 'functions', 'extract_redtail'))
sys.path.insert(0, os.path.join(STEP_FUNCTIONS_PATH, 'functions', 'extract_orion'))
sys.path.insert(0, os.path.join(STEP_FUNCTIONS_PATH, 'functions', 'consolidate_data'))
sys.path.insert(0, os.path.join(STEP_FUNCTIONS_PATH, 'functions', 'calculate_rmd'))
sys.path.insert(0, os.path.join(STEP_FUNCTIONS_PATH, 'functions', 'store_data'))

# Load environment variables - DO NOT hardcode credentials
# These should be set in .env file or environment
os.environ.setdefault('USE_MOCK_DATA', 'false')
os.environ.setdefault('LOG_LEVEL', 'INFO')

router = APIRouter(prefix="/api/compass", tags=["compass-stepfunctions"])

# Store execution results in memory (in production, use Redis or database)
execution_store = {}

class CompassRequest(BaseModel):
    client_email: Optional[str] = None
    client_id: Optional[str] = None
    orion_key: Optional[str] = None
    meeting_id: Optional[str] = None
    trigger_type: str = "api"
    skip_orion: bool = True  # Default to true since we don't have real Orion credentials
    store_data: bool = False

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

class MockContext:
    """Mock Lambda context for local execution"""
    def __init__(self):
        self.aws_request_id = f"local-{uuid.uuid4().hex[:8]}"

async def run_step_functions_locally(execution_id: str, request: CompassRequest):
    """
    Run the Step Functions flow locally by calling Lambda handlers directly.
    This simulates the Step Functions state machine execution.
    """
    try:
        # Import Lambda handlers
        from functions.extract_redtail.handler import lambda_handler as redtail_handler
        from functions.extract_orion.handler import lambda_handler as orion_handler
        from functions.consolidate_data.handler import lambda_handler as consolidate_handler
        from functions.calculate_rmd.handler import lambda_handler as rmd_handler
        from functions.store_data.handler import lambda_handler as store_handler
        
        context = MockContext()
        
        # Update status
        execution_store[execution_id]['status'] = 'RUNNING'
        
        # Step 1: Extract Redtail Data (Parallel)
        redtail_event = {
            "client_email": request.client_email,
            "client_id": request.client_id
        }
        redtail_result = await asyncio.to_thread(redtail_handler, redtail_event, context)
        
        # Step 2: Extract Orion Data (Parallel)
        orion_event = {
            "orion_key": request.orion_key or request.client_id or "GP-001",
            "skip_orion": request.skip_orion
        }
        orion_result = await asyncio.to_thread(orion_handler, orion_event, context)
        
        # Step 3: Consolidate Data
        consolidate_event = {
            "extractionResults": [
                {"redtail": redtail_result},
                {"orion": orion_result}
            ],
            "meeting_id": request.meeting_id or execution_id,
            "trigger_type": request.trigger_type
        }
        consolidation_result = await asyncio.to_thread(consolidate_handler, consolidate_event, context)
        
        # Step 4: Calculate RMD (if applicable)
        rmd_result = None
        if consolidation_result.get('consolidatedData', {}).get('portfolio', {}).get('qualified_balance', 0) > 0:
            rmd_event = {
                "calculations_input": consolidation_result['consolidatedData']['calculations_input']
            }
            rmd_result = await asyncio.to_thread(rmd_handler, rmd_event, context)
        
        # Step 5: Store Data (if requested)
        storage_result = None
        if request.store_data:
            store_event = {
                "compass_data": consolidation_result
            }
            storage_result = await asyncio.to_thread(store_handler, store_event, context)
        
        # Prepare final output
        final_output = {
            "statusCode": 200,
            "message": "Compass data extraction completed successfully",
            "meeting_id": request.meeting_id or execution_id,
            "extraction_timestamp": datetime.utcnow().isoformat(),
            "demographics": consolidation_result.get('consolidatedData', {}).get('demographics', {}),
            "portfolio": consolidation_result.get('consolidatedData', {}).get('portfolio', {}),
            "accounts": consolidation_result.get('consolidatedData', {}).get('accounts', []),
            "calculations": rmd_result.get('rmd_calculations', {}) if rmd_result else None,
            "metadata": {
                "sources": consolidation_result.get('sources', {}),
                "field_count": consolidation_result.get('field_count', 0),
                "execution_id": execution_id
            }
        }
        
        # Update execution store
        execution_store[execution_id]['status'] = 'SUCCEEDED'
        execution_store[execution_id]['completed_at'] = datetime.utcnow().isoformat()
        execution_store[execution_id]['result'] = final_output
        
    except Exception as e:
        # Update execution store with error
        execution_store[execution_id]['status'] = 'FAILED'
        execution_store[execution_id]['completed_at'] = datetime.utcnow().isoformat()
        execution_store[execution_id]['error'] = str(e)
        
        print(f"Step Functions execution failed: {e}")
        import traceback
        traceback.print_exc()

@router.post("/create", response_model=CompassResponse)
async def create_compass(request: CompassRequest, background_tasks: BackgroundTasks):
    """
    Create a new Compass report by triggering the Step Functions flow locally.
    """
    # Validate input
    if not request.client_email and not request.client_id:
        raise HTTPException(
            status_code=400,
            detail="Either client_email or client_id is required"
        )
    
    # Generate execution ID
    execution_id = f"compass-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    
    # Store initial execution state
    execution_store[execution_id] = {
        "execution_id": execution_id,
        "status": "PENDING",
        "started_at": datetime.utcnow().isoformat(),
        "completed_at": None,
        "result": None,
        "error": None,
        "request": request.dict()
    }
    
    # Run Step Functions flow in background
    background_tasks.add_task(run_step_functions_locally, execution_id, request)
    
    return CompassResponse(
        execution_id=execution_id,
        status="ACCEPTED",
        message="Compass extraction started",
        started_at=execution_store[execution_id]['started_at']
    )

@router.get("/status/{execution_id}", response_model=ExecutionStatus)
async def get_execution_status(execution_id: str):
    """
    Get the status of a Compass execution.
    """
    if execution_id not in execution_store:
        raise HTTPException(
            status_code=404,
            detail=f"Execution {execution_id} not found"
        )
    
    execution = execution_store[execution_id]
    
    return ExecutionStatus(
        execution_id=execution_id,
        status=execution['status'],
        started_at=execution['started_at'],
        completed_at=execution.get('completed_at'),
        result=execution.get('result'),
        error=execution.get('error')
    )

@router.get("/{session_id}")
async def get_compass(session_id: str):
    """
    Get Compass data by session/execution ID.
    This endpoint is compatible with the existing UI.
    """
    if session_id not in execution_store:
        # Try to find by partial match (UI might send different format)
        for exec_id in execution_store:
            if session_id in exec_id or exec_id in session_id:
                session_id = exec_id
                break
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Compass session {session_id} not found"
            )
    
    execution = execution_store[session_id]
    
    # Return in format expected by UI
    if execution['status'] == 'SUCCEEDED' and execution['result']:
        return execution['result']
    elif execution['status'] == 'RUNNING':
        return {
            "status": "processing",
            "message": "Compass extraction in progress"
        }
    elif execution['status'] == 'FAILED':
        return {
            "status": "error",
            "error": execution.get('error', 'Unknown error occurred')
        }
    else:
        return {
            "status": execution['status'],
            "message": "Compass data not yet available"
        }

@router.post("")
async def create_compass_legacy(data: Dict[str, Any], background_tasks: BackgroundTasks):
    """
    Legacy endpoint for backward compatibility with existing UI.
    """
    request = CompassRequest(
        client_id=data.get('clientId') or data.get('client_id'),
        client_email=data.get('clientEmail') or data.get('client_email'),
        meeting_id=data.get('activityId') or data.get('meeting_id'),
        skip_orion=True
    )
    
    return await create_compass(request, background_tasks)