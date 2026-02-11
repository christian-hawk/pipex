"""
Topic Generation API endpoints.

Provides endpoints for AI-powered meeting topic generation
and management for wealth management compass meetings.
"""

from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

from src.services.ai_topic_generator import AITopicGenerator, TopicDepartment, TopicPriority
from src.api.v1.compass_local import execution_store

router = APIRouter(prefix="/topics", tags=["topics"])

class TopicGenerateRequest(BaseModel):
    """Request model for topic generation."""
    execution_id: Optional[str] = Field(None, description="Step Functions execution ID with client data")
    client_data: Optional[Dict[str, Any]] = Field(None, description="Direct client data if not using execution")
    calculations: Optional[Dict[str, Any]] = Field(None, description="Financial calculations data")
    num_topics: int = Field(5, ge=1, le=10, description="Number of topics to generate")
    departments: Optional[List[str]] = Field(None, description="Specific departments to cover")
    ai_provider: str = Field("template", description="AI provider: openai, anthropic, gemini, or template")
    meeting_context: Optional[Dict[str, Any]] = Field(None, description="Additional meeting context")

class TopicResponse(BaseModel):
    """Response model for a single topic."""
    topic_id: str
    order_index: int
    department: str
    title: str
    description: str
    talking_points: List[str]
    compliance_checks: List[str]
    priority: str
    estimated_duration: int
    notes: Optional[str]
    action_items: List[str]
    relevant_documents: List[str]
    data_points: Dict[str, Any]
    generated_at: str

class TopicGenerateResponse(BaseModel):
    """Response model for topic generation."""
    topics: List[TopicResponse]
    total_topics: int
    estimated_meeting_duration: int
    compliance_checklist: List[str]
    generation_method: str
    generated_at: str

class TopicTemplateResponse(BaseModel):
    """Response model for topic templates."""
    department: str
    template_name: str
    description: str
    default_talking_points: List[str]
    default_compliance_checks: List[str]
    typical_duration: int

# Store for generated topics
topics_store = {}

@router.post("/generate", response_model=TopicGenerateResponse)
async def generate_topics(request: TopicGenerateRequest) -> TopicGenerateResponse:
    """
    Generate AI-powered meeting topics.
    
    This endpoint generates intelligent meeting topics based on:
    - Client demographics and financial data
    - Current financial calculations (RMD, tax, etc.)
    - Market conditions and opportunities
    - Compliance requirements
    
    Topics are prioritized and include talking points, compliance checks,
    and action items.
    """
    
    # Get client data
    if request.execution_id:
        # Get from Step Functions execution
        if request.execution_id not in execution_store:
            raise HTTPException(status_code=404, detail="Execution not found")
        
        execution = execution_store[request.execution_id]
        if execution["status"] != "SUCCEEDED":
            raise HTTPException(
                status_code=400,
                detail=f"Execution not completed. Status: {execution['status']}"
            )
        
        client_data = execution.get("result", {})
        calculations = execution.get("result", {}).get("calculations", {})
    elif request.client_data:
        client_data = request.client_data
        calculations = request.calculations or {}
    else:
        # Use demo data if nothing provided
        client_data = _get_demo_client_data()
        calculations = _get_demo_calculations()
    
    # Convert department strings to enums
    departments = None
    if request.departments:
        try:
            departments = [TopicDepartment(dept) for dept in request.departments]
        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"Invalid department: {e}")
    
    # Generate topics
    generator = AITopicGenerator(provider=request.ai_provider)
    
    try:
        topics = generator.generate_topics(
            client_data=client_data,
            calculations=calculations,
            meeting_context=request.meeting_context,
            num_topics=request.num_topics,
            departments=departments
        )
        
        # Generate compliance checklist
        compliance_checklist = generator.generate_compliance_checklist(topics)
        
        # Estimate meeting duration
        meeting_duration = generator.estimate_meeting_duration(topics)
        
        # Convert topics to response format and store
        response_topics = []
        for topic in topics:
            topic_id = f"topic-{uuid.uuid4().hex[:8]}"
            topic["topic_id"] = topic_id
            topics_store[topic_id] = topic
            
            response_topics.append(TopicResponse(
                topic_id=topic_id,
                order_index=topic.get("order_index", 1),
                department=topic.get("department", "general"),
                title=topic.get("title", "Topic"),
                description=topic.get("description", ""),
                talking_points=topic.get("talking_points", []),
                compliance_checks=topic.get("compliance_checks", []),
                priority=topic.get("priority", TopicPriority.MEDIUM.value),
                estimated_duration=topic.get("estimated_duration", 15),
                notes=topic.get("notes"),
                action_items=topic.get("action_items", []),
                relevant_documents=topic.get("relevant_documents", []),
                data_points=topic.get("data_points", {}),
                generated_at=topic.get("generated_at", datetime.utcnow().isoformat())
            ))
        
        return TopicGenerateResponse(
            topics=response_topics,
            total_topics=len(response_topics),
            estimated_meeting_duration=meeting_duration,
            compliance_checklist=compliance_checklist,
            generation_method=request.ai_provider,
            generated_at=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Topic generation failed: {str(e)}")

@router.get("/{topic_id}", response_model=TopicResponse)
async def get_topic(topic_id: str) -> TopicResponse:
    """Get a specific generated topic by ID."""
    
    if topic_id not in topics_store:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    topic = topics_store[topic_id]
    
    return TopicResponse(
        topic_id=topic_id,
        order_index=topic.get("order_index", 1),
        department=topic.get("department", "general"),
        title=topic.get("title", "Topic"),
        description=topic.get("description", ""),
        talking_points=topic.get("talking_points", []),
        compliance_checks=topic.get("compliance_checks", []),
        priority=topic.get("priority", TopicPriority.MEDIUM.value),
        estimated_duration=topic.get("estimated_duration", 15),
        notes=topic.get("notes"),
        action_items=topic.get("action_items", []),
        relevant_documents=topic.get("relevant_documents", []),
        data_points=topic.get("data_points", {}),
        generated_at=topic.get("generated_at", datetime.utcnow().isoformat())
    )

@router.put("/{topic_id}")
async def update_topic(topic_id: str, updates: Dict[str, Any]):
    """Update a generated topic."""
    
    if topic_id not in topics_store:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    topic = topics_store[topic_id]
    
    # Update allowed fields
    allowed_fields = [
        "title", "description", "talking_points", 
        "compliance_checks", "notes", "action_items",
        "priority", "estimated_duration"
    ]
    
    for field in allowed_fields:
        if field in updates:
            topic[field] = updates[field]
    
    topic["updated_at"] = datetime.utcnow().isoformat()
    
    return {
        "topic_id": topic_id,
        "status": "updated",
        "updated_fields": list(updates.keys())
    }

@router.delete("/{topic_id}")
async def delete_topic(topic_id: str):
    """Delete a generated topic."""
    
    if topic_id not in topics_store:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    del topics_store[topic_id]
    
    return {
        "topic_id": topic_id,
        "status": "deleted"
    }

@router.get("/departments/list")
async def list_departments():
    """List all available topic departments."""
    
    return {
        "departments": [
            {
                "value": dept.value,
                "name": dept.value.capitalize() + " Department",
                "description": _get_department_description(dept)
            }
            for dept in TopicDepartment
        ]
    }

@router.get("/priorities/list")
async def list_priorities():
    """List all priority levels."""
    
    return {
        "priorities": [
            {
                "value": priority.value,
                "name": priority.value.capitalize(),
                "description": _get_priority_description(priority)
            }
            for priority in TopicPriority
        ]
    }

@router.get("/templates/department/{department}")
async def get_department_templates(department: str):
    """Get template topics for a specific department."""
    
    try:
        dept_enum = TopicDepartment(department)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid department: {department}")
    
    templates = _get_department_templates(dept_enum)
    
    return {
        "department": department,
        "templates": templates
    }

@router.post("/bulk-generate")
async def bulk_generate_topics(
    client_ids: List[str],
    num_topics_per_client: int = 5,
    ai_provider: str = "template"
):
    """
    Generate topics for multiple clients in bulk.
    
    Useful for preparing multiple client meetings in advance.
    """
    
    results = []
    generator = AITopicGenerator(provider=ai_provider)
    
    for client_id in client_ids[:10]:  # Limit to 10 clients
        try:
            # Get client data (simplified for demo)
            client_data = _get_demo_client_data()
            calculations = _get_demo_calculations()
            
            # Generate topics
            topics = generator.generate_topics(
                client_data=client_data,
                calculations=calculations,
                num_topics=num_topics_per_client
            )
            
            results.append({
                "client_id": client_id,
                "status": "success",
                "topics_generated": len(topics)
            })
            
        except Exception as e:
            results.append({
                "client_id": client_id,
                "status": "failed",
                "error": str(e)
            })
    
    return {
        "total_clients": len(client_ids),
        "processed": len(results),
        "results": results
    }

# Helper functions

def _get_demo_client_data() -> Dict[str, Any]:
    """Get demo client data for testing."""
    return {
        "demographics": {
            "client_name": "John Smith",
            "spouse_name": "Jane Smith",
            "client_dob": "1950-05-15",
            "spouse_dob": "1952-08-22",
            "client_since": "2010-01-01",
            "poa_financial": "Jane Smith",
            "poa_healthcare": "Jane Smith",
            "cpa_name": "Robert Johnson CPA",
            "attorney_name": "Sarah Williams Esq"
        },
        "portfolio": {
            "aum_total": 3500000,
            "qualified_balance": 2100000,
            "non_qualified_balance": 1400000,
            "account_count": 5
        },
        "risk_profile": "Moderate Conservative"
    }

def _get_demo_calculations() -> Dict[str, Any]:
    """Get demo calculations for testing."""
    return {
        "rmd": {
            "rmd_required": True,
            "rmd_amount": 85365.85,
            "distribution_factor": 24.6,
            "monthly_rmd": 7113.82,
            "tax_estimate_20pct": 17073.17,
            "tax_estimate_25pct": 21341.46
        },
        "tax_estimates": {
            "effective_rate": 22,
            "marginal_rate": 32,
            "federal_tax": 125000,
            "state_tax": 35000
        },
        "retirement": {
            "years_to_retirement": 0,  # Already retired
            "success_probability": 95,
            "monthly_retirement_income": 15000
        },
        "cash_flow": {
            "net_cash_flow": 5000,
            "monthly_income": 20000,
            "monthly_expenses": 15000
        }
    }

def _get_department_description(dept: TopicDepartment) -> str:
    """Get description for a department."""
    descriptions = {
        TopicDepartment.GROWTH: "Investment growth and portfolio management strategies",
        TopicDepartment.INCOME: "Income planning and distribution strategies",
        TopicDepartment.ESTATE: "Estate planning and wealth transfer",
        TopicDepartment.TAX: "Tax planning and optimization strategies",
        TopicDepartment.RISK: "Risk management and mitigation",
        TopicDepartment.PHILANTHROPY: "Charitable giving and philanthropic planning",
        TopicDepartment.BUSINESS: "Business interests and succession planning",
        TopicDepartment.FAMILY: "Family dynamics and next generation planning"
    }
    return descriptions.get(dept, "General wealth management topics")

def _get_priority_description(priority: TopicPriority) -> str:
    """Get description for a priority level."""
    descriptions = {
        TopicPriority.CRITICAL: "Requires immediate attention",
        TopicPriority.HIGH: "Important topic for this meeting",
        TopicPriority.MEDIUM: "Should be discussed if time permits",
        TopicPriority.LOW: "Can be deferred to next meeting",
        TopicPriority.INFORMATIONAL: "For client awareness only"
    }
    return descriptions.get(priority, "Standard priority")

def _get_department_templates(dept: TopicDepartment) -> List[TopicTemplateResponse]:
    """Get template topics for a department."""
    
    templates_map = {
        TopicDepartment.GROWTH: [
            TopicTemplateResponse(
                department=dept.value,
                template_name="Portfolio Review",
                description="Comprehensive portfolio performance and allocation review",
                default_talking_points=[
                    "YTD and trailing performance",
                    "Asset allocation vs targets",
                    "Rebalancing recommendations"
                ],
                default_compliance_checks=[
                    "Risk tolerance confirmation",
                    "Investment objective review"
                ],
                typical_duration=20
            ),
            TopicTemplateResponse(
                department=dept.value,
                template_name="Market Outlook",
                description="Current market conditions and positioning",
                default_talking_points=[
                    "Economic indicators",
                    "Market trends",
                    "Portfolio positioning"
                ],
                default_compliance_checks=[
                    "Document market discussion",
                    "Client acknowledgment"
                ],
                typical_duration=15
            )
        ],
        TopicDepartment.INCOME: [
            TopicTemplateResponse(
                department=dept.value,
                template_name="RMD Planning",
                description="Required Minimum Distribution strategy",
                default_talking_points=[
                    "RMD calculation and amounts",
                    "Distribution timing",
                    "Tax withholding"
                ],
                default_compliance_checks=[
                    "RMD compliance verification",
                    "Distribution instructions confirmed"
                ],
                typical_duration=15
            ),
            TopicTemplateResponse(
                department=dept.value,
                template_name="Cash Flow Analysis",
                description="Income and expense review",
                default_talking_points=[
                    "Income sources",
                    "Expense analysis",
                    "Cash flow optimization"
                ],
                default_compliance_checks=[
                    "Income needs documented",
                    "Distribution schedule confirmed"
                ],
                typical_duration=20
            )
        ],
        TopicDepartment.ESTATE: [
            TopicTemplateResponse(
                department=dept.value,
                template_name="Estate Document Review",
                description="Review of estate planning documents",
                default_talking_points=[
                    "Will and trust review",
                    "Beneficiary designations",
                    "Power of attorney status"
                ],
                default_compliance_checks=[
                    "Document status verified",
                    "Beneficiaries confirmed"
                ],
                typical_duration=20
            )
        ],
        TopicDepartment.TAX: [
            TopicTemplateResponse(
                department=dept.value,
                template_name="Tax Planning Strategy",
                description="Current year tax planning",
                default_talking_points=[
                    "Tax projection review",
                    "Deduction opportunities",
                    "Estimated payments"
                ],
                default_compliance_checks=[
                    "Tax elections documented",
                    "Withholding confirmed"
                ],
                typical_duration=20
            )
        ]
    }
    
    return templates_map.get(dept, [])