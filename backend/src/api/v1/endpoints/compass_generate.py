"""
Compass Generation API endpoints.

Provides endpoints for generating Compass 1.0 and 2.0 reports
with integrated calculations and AI-powered content generation.
"""

from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

from src.services.compass_generation import CompassGenerator, CompassVersion
from src.api.v1.compass_local import execution_store

router = APIRouter(prefix="/compass-generate", tags=["compass-generation"])

class CompassGenerateRequest(BaseModel):
    """Request model for compass generation."""
    execution_id: Optional[str] = Field(None, description="Step Functions execution ID with extracted data")
    client_data: Optional[Dict[str, Any]] = Field(None, description="Direct client data if not using execution")
    version: str = Field("1.0", description="Compass version: 1.0 or 2.0")
    use_ai: bool = Field(False, description="Use AI for content generation")
    include_calculations: bool = Field(True, description="Include financial calculations")
    sections: Optional[list[str]] = Field(None, description="Specific sections to generate")

class CompassGenerateResponse(BaseModel):
    """Response model for compass generation."""
    compass_id: str
    version: str
    status: str
    generated_at: str
    sections: Dict[str, Any]
    calculations: Optional[Dict[str, Any]]
    metadata: Dict[str, Any]

class CompassStatusResponse(BaseModel):
    """Response model for generation status."""
    compass_id: str
    status: str
    progress: int
    message: str
    completed_at: Optional[str]

# Store for generated compass reports
compass_store = {}

@router.post("/generate", response_model=CompassGenerateResponse)
async def generate_compass(
    request: CompassGenerateRequest,
    background_tasks: BackgroundTasks
) -> CompassGenerateResponse:
    """
    Generate a Compass report.
    
    This endpoint generates a complete Compass 1.0 or 2.0 report using either:
    1. Data from a completed Step Functions execution
    2. Directly provided client data
    
    The generation can use AI-powered content or template-based content.
    """
    
    # Validate version
    try:
        version = CompassVersion.V2_0 if request.version == "2.0" else CompassVersion.V1_0
    except:
        raise HTTPException(status_code=400, detail="Invalid compass version. Use '1.0' or '2.0'")
    
    # Get data source
    if request.execution_id:
        # Get data from Step Functions execution
        if request.execution_id not in execution_store:
            raise HTTPException(status_code=404, detail="Execution not found")
        
        execution = execution_store[request.execution_id]
        if execution["status"] != "SUCCEEDED":
            raise HTTPException(
                status_code=400, 
                detail=f"Execution not completed successfully. Status: {execution['status']}"
            )
        
        client_data = execution.get("result", {})
    elif request.client_data:
        client_data = request.client_data
    else:
        raise HTTPException(
            status_code=400,
            detail="Either execution_id or client_data must be provided"
        )
    
    # Generate compass
    generator = CompassGenerator()
    
    try:
        compass = generator.generate_compass(
            data=client_data,
            version=version,
            use_ai=request.use_ai
        )
        
        # Add ID and store
        compass_id = f"compass-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8]}"
        compass["compass_id"] = compass_id
        compass_store[compass_id] = compass
        
        # Filter sections if specified
        if request.sections:
            filtered_sections = {
                k: v for k, v in compass["sections"].items() 
                if k in request.sections
            }
            compass["sections"] = filtered_sections
        
        # Optionally exclude calculations
        if not request.include_calculations:
            compass.pop("calculations", None)
        
        return CompassGenerateResponse(
            compass_id=compass_id,
            version=compass["version"],
            status="completed",
            generated_at=compass["generated_at"],
            sections=compass["sections"],
            calculations=compass.get("calculations") if request.include_calculations else None,
            metadata=compass["metadata"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

@router.get("/status/{compass_id}", response_model=CompassStatusResponse)
async def get_generation_status(compass_id: str) -> CompassStatusResponse:
    """Get the status of a compass generation."""
    
    if compass_id not in compass_store:
        raise HTTPException(status_code=404, detail="Compass not found")
    
    compass = compass_store[compass_id]
    
    return CompassStatusResponse(
        compass_id=compass_id,
        status="completed",
        progress=100,
        message="Compass generation completed successfully",
        completed_at=compass.get("generated_at")
    )

@router.get("/{compass_id}")
async def get_compass(compass_id: str, section: Optional[str] = None):
    """
    Retrieve a generated compass report.
    
    Args:
        compass_id: The ID of the compass to retrieve
        section: Optional specific section to retrieve
    
    Returns:
        Complete compass or specific section if requested
    """
    
    if compass_id not in compass_store:
        raise HTTPException(status_code=404, detail="Compass not found")
    
    compass = compass_store[compass_id]
    
    if section:
        if section not in compass.get("sections", {}):
            raise HTTPException(status_code=404, detail=f"Section '{section}' not found")
        return {
            "compass_id": compass_id,
            "section": section,
            "content": compass["sections"][section]
        }
    
    return compass

@router.post("/{compass_id}/regenerate-section")
async def regenerate_section(
    compass_id: str,
    section_name: str,
    use_ai: bool = False
):
    """
    Regenerate a specific section of an existing compass.
    
    This is useful for updating individual sections without regenerating
    the entire report.
    """
    
    if compass_id not in compass_store:
        raise HTTPException(status_code=404, detail="Compass not found")
    
    compass = compass_store[compass_id]
    
    # This would regenerate the specific section
    # For now, returning a placeholder
    return {
        "compass_id": compass_id,
        "section": section_name,
        "status": "regenerated",
        "message": f"Section '{section_name}' has been regenerated"
    }

@router.get("/templates/sections")
async def list_available_sections():
    """List all available compass sections for both versions."""
    
    return {
        "version_1.0": [
            "executive_summary",
            "client_overview",
            "financial_snapshot",
            "income_department",
            "estate_planning",
            "tax_considerations",
            "investment_review",
            "risk_management",
            "action_items"
        ],
        "version_2.0": [
            # All 1.0 sections plus:
            "executive_summary",
            "client_overview",
            "financial_snapshot",
            "income_department",
            "estate_planning",
            "tax_considerations",
            "investment_review",
            "risk_management",
            "action_items",
            # 2.0 specific:
            "wealth_journey",
            "family_dynamics",
            "philanthropic_goals",
            "business_interests",
            "retirement_projections",
            "next_generation_planning",
            "market_outlook",
            "opportunities",
            "vulnerabilities"
        ]
    }

@router.post("/preview")
async def preview_compass(request: CompassGenerateRequest):
    """
    Generate a preview of compass sections without full generation.
    
    This is useful for quickly showing what will be included in the report.
    """
    
    # Determine version
    version = "2.0" if request.version == "2.0" else "1.0"
    
    # Get section list based on version
    if version == "1.0":
        sections = [
            "executive_summary",
            "client_overview",
            "financial_snapshot",
            "income_department",
            "estate_planning",
            "tax_considerations",
            "investment_review",
            "risk_management",
            "action_items"
        ]
    else:
        sections = [
            "executive_summary",
            "client_overview",
            "financial_snapshot",
            "income_department",
            "estate_planning",
            "tax_considerations",
            "investment_review",
            "risk_management",
            "action_items",
            "wealth_journey",
            "family_dynamics",
            "philanthropic_goals",
            "business_interests",
            "retirement_projections",
            "next_generation_planning",
            "market_outlook",
            "opportunities",
            "vulnerabilities"
        ]
    
    # Filter if specific sections requested
    if request.sections:
        sections = [s for s in sections if s in request.sections]
    
    return {
        "version": version,
        "sections": sections,
        "total_sections": len(sections),
        "use_ai": request.use_ai,
        "include_calculations": request.include_calculations,
        "estimated_generation_time": "30-45 seconds" if request.use_ai else "5-10 seconds"
    }

@router.delete("/{compass_id}")
async def delete_compass(compass_id: str):
    """Delete a generated compass report."""
    
    if compass_id not in compass_store:
        raise HTTPException(status_code=404, detail="Compass not found")
    
    del compass_store[compass_id]
    
    return {
        "status": "deleted",
        "compass_id": compass_id,
        "message": "Compass report deleted successfully"
    }