"""
FastAPI router for local Compass Step Functions execution.
Simplified version that calls the Lambda functions via subprocess.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict, Any
import subprocess
import json
import os
from datetime import datetime
import uuid
import asyncio
import tempfile

router = APIRouter(prefix="/compass-local", tags=["compass-local"])

# Store execution results in memory
execution_store = {}

class CompassRequest(BaseModel):
    client_email: Optional[str] = None
    client_id: Optional[str] = None
    orion_key: Optional[str] = None
    meeting_id: Optional[str] = None
    trigger_type: str = "api"
    skip_orion: bool = True
    store_data: bool = False

class CompassResponse(BaseModel):
    execution_id: str
    status: str
    message: str
    started_at: str

async def run_step_functions_subprocess(execution_id: str, request: CompassRequest):
    """
    Run Step Functions by calling the test script via subprocess.
    """
    try:
        execution_store[execution_id]['status'] = 'RUNNING'
        
        # Prepare the Python command to run our test script
        backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        step_functions_dir = os.path.join(backend_dir, "step-functions")
        
        # Create a temporary file with the request data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(request.dict(), f)
            request_file = f.name
        
        # Python script to execute
        script = f"""
import sys
import os
import json

# Add paths
sys.path.insert(0, '{step_functions_dir}/functions/extract_redtail')
sys.path.insert(0, '{step_functions_dir}/functions/extract_orion')
sys.path.insert(0, '{step_functions_dir}/functions/consolidate_data')

# Set environment from existing env vars
os.environ['REDTAIL_API_KEY'] = os.getenv('REDTAIL_API_KEY', '')
os.environ['REDTAIL_USERNAME'] = os.getenv('REDTAIL_USERNAME', '')
os.environ['REDTAIL_PASSWORD'] = os.getenv('REDTAIL_PASSWORD', '')
os.environ['USE_MOCK_DATA'] = 'false'
os.environ['LOG_LEVEL'] = 'ERROR'

# Read request
with open('{request_file}') as f:
    request = json.load(f)

class Context:
    aws_request_id = "{execution_id}"

# Import handlers
from handler import lambda_handler as redtail_handler
sys.path[0] = '{step_functions_dir}/functions/extract_orion'
from handler import lambda_handler as orion_handler
sys.path[0] = '{step_functions_dir}/functions/consolidate_data'
from handler import lambda_handler as consolidate_handler

# Execute flow
try:
    # Redtail
    redtail_result = redtail_handler({{
        "client_id": request.get('client_id', '9214')
    }}, Context())
    
    # Orion
    orion_result = orion_handler({{
        "orion_key": request.get('orion_key', 'GP-001'),
        "skip_orion": True
    }}, Context())
    
    # Consolidate
    consolidation_result = consolidate_handler({{
        "extractionResults": [
            {{"redtail": redtail_result}},
            {{"orion": orion_result}}
        ],
        "meeting_id": request.get('meeting_id', '{execution_id}'),
        "trigger_type": request.get('trigger_type', 'api')
    }}, Context())
    
    # Output result
    print(json.dumps({{
        "status": "success",
        "data": consolidation_result.get('consolidatedData', {{}})
    }}))
    
except Exception as e:
    print(json.dumps({{
        "status": "error",
        "error": str(e)
    }}))
"""
        
        # Run the script
        result = await asyncio.create_subprocess_exec(
            'python3', '-c', script,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=step_functions_dir
        )
        
        stdout, stderr = await result.communicate()
        
        # Clean up temp file
        os.unlink(request_file)
        
        if result.returncode == 0 and stdout:
            try:
                output = json.loads(stdout.decode())
                if output['status'] == 'success':
                    execution_store[execution_id]['status'] = 'SUCCEEDED'
                    execution_store[execution_id]['result'] = output['data']
                else:
                    execution_store[execution_id]['status'] = 'FAILED'
                    execution_store[execution_id]['error'] = output.get('error', 'Unknown error')
            except json.JSONDecodeError:
                execution_store[execution_id]['status'] = 'FAILED'
                execution_store[execution_id]['error'] = f"Invalid output: {stdout.decode()[:200]}"
        else:
            execution_store[execution_id]['status'] = 'FAILED'
            execution_store[execution_id]['error'] = stderr.decode() if stderr else "Execution failed"
        
        execution_store[execution_id]['completed_at'] = datetime.utcnow().isoformat()
        
    except Exception as e:
        execution_store[execution_id]['status'] = 'FAILED'
        execution_store[execution_id]['error'] = str(e)
        execution_store[execution_id]['completed_at'] = datetime.utcnow().isoformat()

@router.post("/create", response_model=CompassResponse)
async def create_compass(request: CompassRequest, background_tasks: BackgroundTasks):
    """Create a new Compass report using local Step Functions."""
    
    if not request.client_email and not request.client_id:
        # Default to test client
        request.client_id = "9214"
    
    execution_id = f"compass-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8]}"
    
    execution_store[execution_id] = {
        "execution_id": execution_id,
        "status": "PENDING",
        "started_at": datetime.utcnow().isoformat(),
        "completed_at": None,
        "result": None,
        "error": None
    }
    
    background_tasks.add_task(run_step_functions_subprocess, execution_id, request)
    
    return CompassResponse(
        execution_id=execution_id,
        status="ACCEPTED",
        message="Compass extraction started",
        started_at=execution_store[execution_id]['started_at']
    )

@router.get("/status/{execution_id}")
async def get_status(execution_id: str):
    """Get execution status."""
    
    if execution_id not in execution_store:
        raise HTTPException(status_code=404, detail="Execution not found")
    
    return execution_store[execution_id]

@router.get("/{session_id}")
async def get_compass(session_id: str):
    """Get compass data - compatible with existing UI."""
    
    # Find execution
    exec_id = None
    for eid in execution_store:
        if session_id in eid or eid in session_id:
            exec_id = eid
            break
    
    if not exec_id:
        # Return mock data for testing
        return {
            "demographics": {
                "client_name": "Test Client",
                "status": "Active"
            },
            "portfolio": {
                "aum_total": 1000000,
                "account_count": 2
            }
        }
    
    execution = execution_store[exec_id]
    
    if execution['status'] == 'SUCCEEDED':
        return execution['result']
    elif execution['status'] == 'RUNNING':
        return {"status": "processing"}
    else:
        return {"status": "error", "error": execution.get('error')}

# Legacy endpoint for UI compatibility
@router.post("")
async def create_compass_legacy(data: Dict[str, Any], background_tasks: BackgroundTasks):
    """Legacy endpoint for UI."""
    request = CompassRequest(
        client_id=data.get('clientId') or data.get('client_id') or "9214",
        meeting_id=data.get('activityId'),
        skip_orion=True
    )
    return await create_compass(request, background_tasks)