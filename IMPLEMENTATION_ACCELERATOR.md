# TAI-Evexia Implementation Accelerator
## Concrete Code References & UI-API Mapping

## 1. UI Pages to API Endpoints Mapping

### Page: Search Home (`/households/search-home`)
**File**: `app/src/app/features/households/search-home/search-home.ts`

**Required APIs**:
```typescript
// Backend endpoints needed
POST /api/v1/clients/search
GET /api/v1/households/{id}
GET /api/v1/households/{id}/meetings

// Step Functions trigger
POST /api/v1/compass/validate-client
```

**Implementation**:
```typescript
// search-home.service.ts
export class SearchHomeService {
  async searchClient(email: string) {
    // 1. Search client in Redtail via Lambda
    const client = await this.api.post('/clients/search', { email });
    
    // 2. Get household info
    const household = await this.api.get(`/households/${client.household_id}`);
    
    // 3. Return consolidated data
    return { client, household };
  }
}
```

### Page: New Compass Step 1 (`/compass/new-compass-step-1`)
**File**: `app/src/app/features/compass/new-compass-step-1/new-compass-step-1.ts`

**Required APIs**:
```typescript
GET /api/v1/households/{id}/meetings
POST /api/v1/compass/validate-meeting
```

**Current Code** (line 55-65 in new-compass-step-1.ts):
```typescript
// This needs to be updated to call Step Functions
public selectMeeting(meeting: iMeeting): void {
  this.selectedMeeting = meeting;
  this.onMeetingSelected.emit(meeting);
}
```

**Updated Implementation**:
```typescript
public async selectMeeting(meeting: iMeeting): Promise<void> {
  this.selectedMeeting = meeting;
  
  // Validate meeting can be used for Compass
  const validation = await this.compassApi.validateMeeting(meeting.id);
  if (validation.valid) {
    this.onMeetingSelected.emit(meeting);
  } else {
    this.toaster.error(validation.message);
  }
}
```

### Page: New Compass Step 2 (`/compass/new-compass-step-2`)
**File**: `app/src/app/features/compass/new-compass-step-2/new-compass-step-2.ts`

**Required APIs**:
```typescript
POST /api/v1/compass/create  // Triggers Step Function
GET /api/v1/compass/{id}/status  // Poll for completion
WS /api/v1/compass/{id}/subscribe  // WebSocket for real-time updates
```

**Current Code** (line 91-104):
```typescript
public createCompass(): Promise<void> {
  return this.service.createCompass(this.meetingId!)
    .then((rs) => {
      console.log("rs ", rs);
      this.onCompassCreated.emit(rs);
      this.setSync();
    })
}
```

**Updated Implementation with Step Functions**:
```typescript
public async createCompass(): Promise<void> {
  try {
    // 1. Trigger Step Function execution
    const execution = await this.compassApi.createCompass({
      meetingId: this.meetingId,
      clientId: this.clientId,
      trigger: 'manual'
    });
    
    // 2. Subscribe to WebSocket for real-time updates
    this.websocket.subscribe(`/compass/${execution.compassId}`, (update) => {
      this.updateSyncCard(update.source, update.status);
      
      if (update.status === 'completed') {
        this.onCompassCreated.emit(update.compass);
      }
    });
    
    // 3. Start polling as fallback
    this.pollForCompletion(execution.compassId);
  } catch (error) {
    this.setFailedSync();
    this.toaster.error('Error creating compass!');
  }
}

private updateSyncCard(source: string, status: string): void {
  const cardIndex = this.syncCards.findIndex(c => c.type === source);
  if (cardIndex >= 0) {
    this.syncCards[cardIndex] = {
      ...this.syncCards[cardIndex],
      status: status === 'completed' ? 'Synced' : status,
      last_sync: status === 'completed' ? new Date() : undefined
    };
  }
}
```

### Page: New Compass Step 3 (`/compass/new-compass-step-3`)
**File**: `app/src/app/features/compass/new-compass-step-3/new-compass-step-3.ts`

**Required APIs**:
```typescript
GET /api/v1/compass/{id}  // Get all 77 fields
PUT /api/v1/compass/{id}/fields  // Update specific fields
POST /api/v1/compass/{id}/refresh  // Refresh from APIs
POST /api/v1/ai/generate-topics  // AI topic generation
```

### Page: New Compass Step 4 (`/compass/new-compass-step-4`)
**File**: `app/src/app/features/compass/new-compass-step-4/new-compass-step-4.ts`

**Required APIs**:
```typescript
POST /api/v1/compass/{id}/finalize  // Generate PDF
GET /api/v1/compass/{id}/pdf  // Download PDF
POST /api/v1/compass/{id}/email  // Email to client
```

## 2. Lambda Function Implementations from Existing Code

### Lambda: `extract-redtail-data`
**Source**: `evexia-dagster/compass_etl/resources/redtail_client.py`

```python
# backend/lambdas/extract_redtail/handler.py
import json
import boto3
import base64
import requests
from typing import Dict, Any

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Extract all 23 fields from Redtail CRM.
    Port of RedtailAPIResource from evexia-dagster.
    """
    
    # Get credentials from Secrets Manager
    secrets = boto3.client('secretsmanager')
    credentials = json.loads(
        secrets.get_secret_value(SecretId='redtail-credentials')['SecretString']
    )
    
    # Authenticate (from line 71-100 of redtail_client.py)
    def get_user_key():
        credentials_str = f"{credentials['api_key']}:{credentials['username']}:{credentials['password']}"
        encoded = base64.b64encode(credentials_str.encode()).decode()
        
        response = requests.get(
            "https://crm.redtailtechnology.com/api/public/v1/authentication",
            headers={"Authorization": f"Basic {encoded}"},
            timeout=30
        )
        data = response.json()
        return data["authenticated_user"]["user_key"]
    
    user_key = get_user_key()
    
    # Headers for all requests (from line 108-112)
    headers = {
        "Authorization": f"Apikey {credentials['api_key']}",
        "UserKey": user_key,
        "Content-Type": "application/json"
    }
    
    # Get contact data (from line 145-176)
    contact_id = event['client_info']['redtail_id']
    base_url = "https://crm.redtailtechnology.com/api/public/v1"
    
    # Fetch contact details
    contact_response = requests.get(
        f"{base_url}/contacts/{contact_id}",
        headers=headers,
        timeout=30
    )
    contact = contact_response.json()
    
    # Fetch UDFs (from line 256-270)
    udf_response = requests.get(
        f"{base_url}/contacts/{contact_id}/udf",
        headers=headers,
        timeout=30
    )
    udfs = udf_response.json()
    
    # Fetch notes
    notes_response = requests.get(
        f"{base_url}/contacts/{contact_id}/notes",
        headers=headers,
        timeout=30
    )
    notes = notes_response.json()
    
    # Map to our 23 fields (from DETAILED_IMPLEMENTATION_PLAN.md lines 78-102)
    mapped_data = {
        "client_name": f"{contact.get('first_name', '')} {contact.get('last_name', '')}",
        "spouse_name": contact.get('spouse_name'),
        "client_dob": contact.get('date_of_birth'),
        "spouse_dob": contact.get('spouse_dob'),
        "phone": contact.get('phones', [{}])[0].get('number') if contact.get('phones') else None,
        "email": contact.get('emails', [{}])[0].get('address') if contact.get('emails') else None,
        "address": format_address(contact.get('addresses', [{}])[0]),
        "emergency_contact": udfs.get('emergency_contact'),
        "trusted_contact": udfs.get('trusted_contact'),
        "poa_financial": udfs.get('poa_financial'),
        "poa_healthcare": udfs.get('poa_healthcare'),
        "beneficiaries": udfs.get('beneficiaries'),
        "estate_docs_location": udfs.get('estate_docs_location'),
        "cpa_name": contact.get('professionals', {}).get('cpa'),
        "attorney_name": contact.get('professionals', {}).get('attorney'),
        "insurance_agent": contact.get('professionals', {}).get('insurance'),
        "last_review_date": contact.get('servicing', {}).get('last_review'),
        "next_review_date": contact.get('servicing', {}).get('next_review'),
        "notes": notes.get('notes', [{}])[0].get('text') if notes.get('notes') else None,
        "tags": [tag['name'] for tag in contact.get('tag_memberships', [])],
        "category": contact.get('category'),
        "status": contact.get('status', {}).get('name'),
        "client_since": contact.get('client_since')
    }
    
    return {
        "source": "redtail",
        "data": mapped_data,
        "raw_data": {
            "contact": contact,
            "udfs": udfs,
            "notes": notes
        },
        "extraction_timestamp": context.aws_request_id
    }

def format_address(address_obj):
    """Format address object into string"""
    if not address_obj:
        return None
    parts = [
        address_obj.get('street'),
        address_obj.get('city'),
        address_obj.get('state'),
        address_obj.get('zip')
    ]
    return ', '.join(filter(None, parts))
```

### Lambda: `calculate-rmd`
**Source**: `evexia-dagster/compass_etl/calculations/rmd_calculator.py`

```python
# backend/lambdas/calculate_rmd/handler.py
import json
from datetime import date, datetime
from typing import Dict, Any
from decimal import Decimal, ROUND_HALF_UP

# Copy the entire RMDCalculator class from rmd_calculator.py (lines 29-322)
# Including the UNIFORM_LIFETIME_TABLE (lines 42-56)

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Calculate RMDs using the ported RMDCalculator.
    Input from consolidated data includes client DOB and account balances.
    """
    
    # Extract data from event
    consolidated_data = event['consolidated_data']
    client_dob = datetime.strptime(
        consolidated_data['client_dob'], '%Y-%m-%d'
    ).date()
    spouse_dob = None
    if consolidated_data.get('spouse_dob'):
        spouse_dob = datetime.strptime(
            consolidated_data['spouse_dob'], '%Y-%m-%d'
        ).date()
    
    # Get qualified accounts from Orion data
    accounts = []
    for account in consolidated_data.get('accounts', []):
        if account.get('qualified') and 'roth' not in account.get('type', '').lower():
            accounts.append({
                "id": account['account_id'],
                "name": account['account_name'],
                "type": account['account_type'],
                "balance": account['balance'],
                "owner": account['owner'],
                "qualified": True
            })
    
    # Calculate RMDs
    calculator = RMDCalculator()
    
    # Current year RMDs
    current_year_rmds = calculator.calculate_household_rmds(
        accounts=accounts,
        primary_birth_date=client_dob,
        spouse_birth_date=spouse_dob,
        calculation_year=date.today().year
    )
    
    # Next year RMDs
    next_year_rmds = calculator.calculate_household_rmds(
        accounts=accounts,
        primary_birth_date=client_dob,
        spouse_birth_date=spouse_dob,
        calculation_year=date.today().year + 1
    )
    
    # 10-year projection
    total_qualified = sum(acc['balance'] for acc in accounts)
    projection = calculator.project_future_rmds(
        current_balance=total_qualified,
        birth_date=client_dob,
        years_to_project=10,
        growth_rate=0.06,
        starting_year=date.today().year
    )
    
    return {
        "calculation_type": "rmd",
        "results": {
            "current_year": current_year_rmds,
            "next_year": next_year_rmds,
            "ten_year_projection": projection,
            "summary": {
                "total_rmd": current_year_rmds['total_rmd'],
                "monthly_rmd": current_year_rmds['total_monthly'],
                "years_to_rmd": max(0, calculator.get_rmd_age(client_dob.year) - (date.today().year - client_dob.year))
            }
        },
        "calculation_timestamp": datetime.now().isoformat()
    }
```

### Lambda: `generate-ai-topics`
**Source**: `evexia-dagster/api/services/ai_topic_generator.py`

```python
# backend/lambdas/generate_ai_topics/handler.py
import json
import os
import boto3
from typing import Dict, Any

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Generate AI topics using OpenAI/Anthropic/Gemini.
    Port of AITopicGenerator from evexia-dagster.
    """
    
    # Get API keys from Secrets Manager
    secrets = boto3.client('secretsmanager')
    
    # Determine which provider to use
    provider = event.get('provider', 'openai')
    
    if provider == 'openai':
        return generate_openai_topics(event, secrets)
    elif provider == 'anthropic':
        return generate_anthropic_topics(event, secrets)
    elif provider == 'gemini':
        return generate_gemini_topics(event, secrets)
    else:
        return generate_mock_topics(event)

def generate_openai_topics(event: Dict, secrets) -> Dict:
    """Generate topics using OpenAI GPT-4"""
    from openai import OpenAI
    
    # Get API key
    api_key = json.loads(
        secrets.get_secret_value(SecretId='openai-api-key')['SecretString']
    )['api_key']
    
    client = OpenAI(api_key=api_key)
    
    # Build prompt (from ai_topic_generator.py lines 86-116)
    client_data = event['client_data']
    prompt = f"""
    Generate two comprehensive meeting topics for {client_data['client_name']}:
    1. Growth Department Review
    2. Income Department Review
    
    Client Information:
    - Risk Tolerance: {client_data.get('risk_tolerance', 'Moderate')}
    - Annual Income Need: ${client_data.get('income_need_amount', 150000):,.0f}
    - Portfolio Value: ${client_data.get('portfolio_value', 0):,.0f}
    - Annual Advisory Summary: {client_data.get('annual_advisory_summary', 'N/A')}
    - Estate Distribution Plan: {client_data.get('estate_distribution_plan', 'N/A')}
    
    Return a JSON object with the following structure:
    {{
        "topics": [
            {{
                "title": "Growth Department Review",
                "content": "Detailed content with bullet points...",
                "compliance_checks": ["annual_review", "fees_disclosed", "crypto_discussed"]
            }},
            {{
                "title": "Income Department Review",
                "content": "Detailed content with bullet points...",
                "compliance_checks": ["comfort_spectrum"]
            }}
        ]
    }}
    """
    
    response = client.chat.completions.create(
        model="gpt-4-turbo-preview",
        messages=[
            {"role": "system", "content": "You are a financial advisor assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        response_format={"type": "json_object"}
    )
    
    topics = json.loads(response.choices[0].message.content)
    
    return {
        "provider": "openai",
        "topics": topics['topics'],
        "generation_timestamp": context.aws_request_id
    }

def generate_mock_topics(event: Dict) -> Dict:
    """Generate mock topics for testing (from lines 348-381)"""
    client_data = event['client_data']
    return {
        "provider": "mock",
        "topics": [
            {
                "title": "Growth Department Review",
                "content": f"""Portfolio Performance Analysis for {client_data['client_name']}:
• YTD Return: +12.4% vs Benchmark +10.2%
• Asset Allocation: 70% Equities, 25% Fixed Income, 5% Alternatives
• Rebalancing Recommendation: Consider reducing tech exposure from 35% to 30%
• Tax-Loss Harvesting Opportunities: $15,000 in realized gains can be offset
• Risk Metrics: Portfolio volatility within target range at 14.2%
• Risk Tolerance: {client_data.get('risk_tolerance', 'Moderate')}""",
                "compliance_checks": {
                    "annual_review_complete": False,
                    "fees_disclosed": False,
                    "crypto_discussed": False
                }
            },
            {
                "title": "Income Department Review",
                "content": f"""Income Planning for {client_data['client_name']}:
• Current Annual Income Need: ${client_data.get('income_need_amount', 150000):,.0f}
• Projected Portfolio Income: ${client_data.get('income_need_amount', 150000) * 1.1:,.0f}
• Distribution Strategy: Monthly distributions from dividend portfolio
• Tax-Efficient Withdrawal Sequence: Taxable → Tax-Deferred → Tax-Free
• Inflation Adjustment: 3% annual increase built into projections
• Cash Reserve: Maintain 6-12 months of expenses in money market""",
                "compliance_checks": {
                    "comfort_spectrum_confirmed": False
                }
            }
        ]
    }
```

## 3. Backend FastAPI Endpoints Implementation

### Main Compass Controller
```python
# backend/src/api/v1/compass.py
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any
import boto3
import json

router = APIRouter(prefix="/api/v1/compass")
step_functions = boto3.client('stepfunctions')

@router.post("/create")
async def create_compass(
    request: Dict[str, Any],
    background_tasks: BackgroundTasks
):
    """
    Trigger Step Functions execution for Compass creation.
    This replaces the Dagster job trigger.
    """
    
    # Start Step Functions execution
    execution = step_functions.start_execution(
        stateMachineArn=os.environ['COMPASS_STATE_MACHINE_ARN'],
        input=json.dumps({
            "client_id": request['clientId'],
            "meeting_id": request['meetingId'],
            "trigger_type": request.get('trigger', 'manual')
        })
    )
    
    # Create initial database record
    compass_id = create_compass_record(
        client_id=request['clientId'],
        meeting_id=request['meetingId'],
        status='processing',
        execution_arn=execution['executionArn']
    )
    
    # Start background task to monitor execution
    background_tasks.add_task(
        monitor_execution,
        execution['executionArn'],
        compass_id
    )
    
    return {
        "compass_id": compass_id,
        "execution_arn": execution['executionArn'],
        "status": "processing"
    }

@router.get("/{compass_id}/status")
async def get_compass_status(compass_id: str):
    """
    Get current status of Compass processing.
    Used for polling if WebSocket unavailable.
    """
    compass = get_compass_from_db(compass_id)
    
    if compass['execution_arn']:
        execution = step_functions.describe_execution(
            executionArn=compass['execution_arn']
        )
        
        return {
            "compass_id": compass_id,
            "status": execution['status'],
            "output": json.loads(execution.get('output', '{}')) if execution.get('output') else None
        }
    
    return {"compass_id": compass_id, "status": compass['status']}

@router.post("/{compass_id}/refresh")
async def refresh_compass_data(compass_id: str):
    """
    Re-trigger Step Functions to refresh data from APIs.
    """
    compass = get_compass_from_db(compass_id)
    
    # Start new execution with refresh flag
    execution = step_functions.start_execution(
        stateMachineArn=os.environ['COMPASS_STATE_MACHINE_ARN'],
        input=json.dumps({
            "client_id": compass['client_id'],
            "meeting_id": compass['meeting_id'],
            "compass_id": compass_id,
            "trigger_type": "refresh"
        })
    )
    
    # Update compass record
    update_compass_record(
        compass_id,
        status='refreshing',
        execution_arn=execution['executionArn']
    )
    
    return {
        "compass_id": compass_id,
        "execution_arn": execution['executionArn'],
        "status": "refreshing"
    }

@router.websocket("/{compass_id}/subscribe")
async def websocket_endpoint(websocket: WebSocket, compass_id: str):
    """
    WebSocket for real-time updates during Step Functions execution.
    """
    await websocket.accept()
    
    try:
        while True:
            # Get execution status
            compass = get_compass_from_db(compass_id)
            if compass['execution_arn']:
                execution = step_functions.describe_execution(
                    executionArn=compass['execution_arn']
                )
                
                # Send status update
                await websocket.send_json({
                    "type": "status",
                    "status": execution['status'],
                    "timestamp": datetime.now().isoformat()
                })
                
                # If completed, send final data
                if execution['status'] in ['SUCCEEDED', 'FAILED']:
                    await websocket.send_json({
                        "type": "complete",
                        "status": execution['status'],
                        "data": get_compass_data(compass_id)
                    })
                    break
            
            await asyncio.sleep(2)  # Poll every 2 seconds
            
    except WebSocketDisconnect:
        pass
```

## 4. Step Functions State Machine Definition

```json
{
  "Comment": "Compass Data Extraction State Machine",
  "StartAt": "ValidateInput",
  "States": {
    "ValidateInput": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:${AWS_ACCOUNT}:function:validate-compass-input",
      "ResultPath": "$.validation",
      "Next": "CheckCache",
      "Catch": [{
        "ErrorEquals": ["ValidationError"],
        "Next": "HandleValidationError"
      }]
    },
    
    "CheckCache": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:${AWS_ACCOUNT}:function:check-cache",
      "ResultPath": "$.cache",
      "Next": "CacheDecision"
    },
    
    "CacheDecision": {
      "Type": "Choice",
      "Choices": [{
        "Variable": "$.cache.hasValidCache",
        "BooleanEquals": true,
        "Next": "UseCachedData"
      }],
      "Default": "ParallelExtraction"
    },
    
    "UseCachedData": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:${AWS_ACCOUNT}:function:use-cached-data",
      "Next": "RunCalculations"
    },
    
    "ParallelExtraction": {
      "Type": "Parallel",
      "ResultPath": "$.extractionResults",
      "Next": "ConsolidateData",
      "Branches": [
        {
          "StartAt": "ExtractRedtailData",
          "States": {
            "ExtractRedtailData": {
              "Type": "Task",
              "Resource": "arn:aws:lambda:us-east-1:${AWS_ACCOUNT}:function:extract-redtail-data",
              "ResultPath": "$.redtailData",
              "Retry": [{
                "ErrorEquals": ["RateLimitException"],
                "IntervalSeconds": 2,
                "MaxAttempts": 3,
                "BackoffRate": 2
              }],
              "End": true
            }
          }
        },
        {
          "StartAt": "ExtractOrionData",
          "States": {
            "ExtractOrionData": {
              "Type": "Task",
              "Resource": "arn:aws:lambda:us-east-1:${AWS_ACCOUNT}:function:extract-orion-data",
              "ResultPath": "$.orionData",
              "Retry": [{
                "ErrorEquals": ["TokenExpiredException"],
                "IntervalSeconds": 1,
                "MaxAttempts": 2
              }],
              "End": true
            }
          }
        }
      ]
    },
    
    "ConsolidateData": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:${AWS_ACCOUNT}:function:consolidate-compass-data",
      "ResultPath": "$.consolidatedData",
      "Next": "RunCalculations"
    },
    
    "RunCalculations": {
      "Type": "Parallel",
      "ResultPath": "$.calculations",
      "Next": "GenerateAITopics",
      "Branches": [
        {
          "StartAt": "CalculateRMD",
          "States": {
            "CalculateRMD": {
              "Type": "Task",
              "Resource": "arn:aws:lambda:us-east-1:${AWS_ACCOUNT}:function:calculate-rmd",
              "End": true
            }
          }
        },
        {
          "StartAt": "CalculateTax",
          "States": {
            "CalculateTax": {
              "Type": "Task",
              "Resource": "arn:aws:lambda:us-east-1:${AWS_ACCOUNT}:function:calculate-tax",
              "End": true
            }
          }
        },
        {
          "StartAt": "CalculateIncome",
          "States": {
            "CalculateIncome": {
              "Type": "Task",
              "Resource": "arn:aws:lambda:us-east-1:${AWS_ACCOUNT}:function:calculate-income",
              "End": true
            }
          }
        }
      ]
    },
    
    "GenerateAITopics": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:${AWS_ACCOUNT}:function:generate-ai-topics",
      "ResultPath": "$.aiTopics",
      "Next": "StoreCompassData",
      "Catch": [{
        "ErrorEquals": ["States.ALL"],
        "ResultPath": "$.aiTopics",
        "Next": "StoreCompassData"
      }]
    },
    
    "StoreCompassData": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:${AWS_ACCOUNT}:function:store-compass-data",
      "Next": "NotifyCompletion"
    },
    
    "NotifyCompletion": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:${AWS_ACCOUNT}:function:notify-completion",
      "End": true
    },
    
    "HandleValidationError": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:${AWS_ACCOUNT}:function:handle-error",
      "End": true
    }
  }
}
```

## 5. Terraform Infrastructure as Code

```hcl
# infrastructure/terraform/step_functions.tf

# Step Functions State Machine
resource "aws_sfn_state_machine" "compass_extraction" {
  name     = "compass-data-extraction"
  role_arn = aws_iam_role.step_functions_execution.arn
  
  definition = templatefile("${path.module}/state_machine.json", {
    AWS_ACCOUNT = data.aws_caller_identity.current.account_id
  })
  
  logging_configuration {
    log_destination        = "${aws_cloudwatch_log_group.step_functions.arn}:*"
    include_execution_data = true
    level                  = "ALL"
  }
  
  tracing_configuration {
    enabled = true
  }
}

# Lambda Functions
locals {
  lambda_functions = [
    "validate-compass-input",
    "extract-redtail-data",
    "extract-orion-data",
    "consolidate-compass-data",
    "calculate-rmd",
    "calculate-tax",
    "calculate-income",
    "generate-ai-topics",
    "store-compass-data",
    "notify-completion",
    "handle-error"
  ]
}

resource "aws_lambda_function" "compass_functions" {
  for_each = toset(local.lambda_functions)
  
  function_name = each.key
  runtime       = "python3.11"
  handler       = "handler.lambda_handler"
  timeout       = each.key == "extract-redtail-data" ? 120 : 30
  memory_size   = each.key == "extract-redtail-data" ? 1024 : 512
  
  filename         = "${path.module}/lambdas/${each.key}.zip"
  source_code_hash = filebase64sha256("${path.module}/lambdas/${each.key}.zip")
  
  role = aws_iam_role.lambda_execution.arn
  
  environment {
    variables = {
      SECRETS_MANAGER_ARN = aws_secretsmanager_secret.api_credentials.arn
      DATABASE_URL        = aws_db_instance.compass_db.endpoint
      S3_BUCKET           = aws_s3_bucket.compass_pdfs.id
    }
  }
  
  layers = [
    aws_lambda_layer_version.compass_common.arn
  ]
}

# Lambda Layer for Common Code
resource "aws_lambda_layer_version" "compass_common" {
  filename   = "${path.module}/layers/compass_common.zip"
  layer_name = "compass-common"
  
  compatible_runtimes = ["python3.11"]
  
  description = "Common libraries for Compass Lambda functions"
}

# API Gateway for triggering
resource "aws_api_gateway_rest_api" "compass_api" {
  name        = "compass-api"
  description = "API for triggering Compass Step Functions"
}

resource "aws_api_gateway_resource" "compass_trigger" {
  rest_api_id = aws_api_gateway_rest_api.compass_api.id
  parent_id   = aws_api_gateway_rest_api.compass_api.root_resource_id
  path_part   = "compass"
}

resource "aws_api_gateway_method" "compass_create" {
  rest_api_id   = aws_api_gateway_rest_api.compass_api.id
  resource_id   = aws_api_gateway_resource.compass_trigger.id
  http_method   = "POST"
  authorization = "API_KEY"
}

# EventBridge for scheduled polling
resource "aws_cloudwatch_event_rule" "compass_polling" {
  name                = "compass-polling"
  description         = "Poll for new Redtail meetings"
  schedule_expression = "rate(15 minutes)"
  state               = "ENABLED"
}

resource "aws_cloudwatch_event_target" "compass_polling_target" {
  rule      = aws_cloudwatch_event_rule.compass_polling.name
  target_id = "CompassStepFunction"
  arn       = aws_sfn_state_machine.compass_extraction.arn
  role_arn  = aws_iam_role.events_invoke_sfn.arn
  
  input_transformer {
    input_paths = {
      time = "$.time"
    }
    input_template = jsonencode({
      trigger_type = "scheduled"
      timestamp    = "<time>"
    })
  }
}
```

## 6. Reusable Components Summary

### From evexia-dagster (can be directly ported):
1. **RMD Calculator** (`rmd_calculator.py`) - 380 lines, fully portable
2. **Tax Calculator** (`tax_calculator.py`) - Needs minor Lambda adjustments
3. **Income Calculator** (`income_calculator.py`) - Fully portable
4. **Compass Processor** (`compass_processor.py`) - Split into multiple Lambdas
5. **Redtail Client** (`redtail_client.py`) - Extract auth and API logic
6. **Orion Client** (`orion_client.py`) - OAuth2 flow reusable

### From current tai-evexia frontend:
1. **Compass Service** (`compass.service.ts`) - Add Step Functions support
2. **Compass API** (`compass.api.ts`) - Add new endpoints
3. **Sync Cards** (`sync-card.component.ts`) - Update for real-time status

## 7. Immediate Development Tasks

### Week 1 Priority:
1. **Day 1**: Set up AWS account and create first Lambda function template
2. **Day 2**: Port `extract-redtail-data` Lambda using existing code
3. **Day 3**: Deploy minimal Step Functions pipeline with mock data
4. **Day 4**: Update frontend `new-compass-step-2` for Step Functions
5. **Day 5**: Implement WebSocket for real-time updates

### Testing Strategy:
```bash
# Local Lambda testing
sam local start-lambda
sam local invoke extract-redtail-data -e events/test_event.json

# Step Functions testing
aws stepfunctions start-execution \
  --state-machine-arn arn:aws:states:us-east-1:123456789012:stateMachine:compass-extraction \
  --input '{"client_id": "garry-peters", "meeting_id": "test-meeting"}'
```

## Conclusion

This accelerator document provides:
1. **Clear UI-to-API mappings** for all 4 Compass creation steps
2. **Concrete Lambda implementations** using existing code
3. **Complete Step Functions definition** ready for deployment
4. **Terraform infrastructure** for automated deployment
5. **Specific code references** with line numbers from existing codebase
6. **Immediate action items** for Week 1 development

All Lambda functions can reuse 80-90% of existing evexia-dagster code with minor modifications for the Lambda runtime environment.