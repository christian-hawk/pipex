# TAI-Evexia Step Functions Architecture

## Overview
Based on the ADD v3.1 document, the system will use AWS Step Functions with Lambda functions for on-demand data extraction from Redtail and Orion, replacing the Dagster ETL approach.

## Architecture Decision Rationale

### Why Step Functions Over Dagster
1. **On-Demand Integration**: This is not ETL - it's event-driven data capture
2. **Low Volume**: Only 5-10 events per day
3. **Low Latency**: Need response in seconds/minutes, not batch processing
4. **Operational Visibility**: Better monitoring and fault isolation
5. **Cost Effective**: Pay-per-execution vs always-running Dagster instance

## State Machine Architecture

### Main Orchestration Flow

```json
{
  "Comment": "Compass Data Extraction State Machine",
  "StartAt": "ValidateInput",
  "States": {
    "ValidateInput": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:ACCOUNT:function:validate-compass-input",
      "Next": "ParallelExtraction",
      "Catch": [{
        "ErrorEquals": ["ValidationError"],
        "Next": "HandleValidationError"
      }]
    },
    
    "ParallelExtraction": {
      "Type": "Parallel",
      "Next": "ConsolidateData",
      "Branches": [
        {
          "StartAt": "ExtractRedtailData",
          "States": {
            "ExtractRedtailData": {
              "Type": "Task",
              "Resource": "arn:aws:lambda:us-east-1:ACCOUNT:function:extract-redtail-data",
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
              "Resource": "arn:aws:lambda:us-east-1:ACCOUNT:function:extract-orion-data",
              "Retry": [{
                "ErrorEquals": ["TokenExpiredException"],
                "IntervalSeconds": 1,
                "MaxAttempts": 2
              }],
              "End": true
            }
          }
        }
      ],
      "Catch": [{
        "ErrorEquals": ["States.ALL"],
        "Next": "HandleExtractionError"
      }]
    },
    
    "ConsolidateData": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:ACCOUNT:function:consolidate-compass-data",
      "Next": "RunCalculations"
    },
    
    "RunCalculations": {
      "Type": "Parallel",
      "Next": "StoreCompassData",
      "Branches": [
        {
          "StartAt": "CalculateRMD",
          "States": {
            "CalculateRMD": {
              "Type": "Task",
              "Resource": "arn:aws:lambda:us-east-1:ACCOUNT:function:calculate-rmd",
              "End": true
            }
          }
        },
        {
          "StartAt": "CalculateTax",
          "States": {
            "CalculateTax": {
              "Type": "Task",
              "Resource": "arn:aws:lambda:us-east-1:ACCOUNT:function:calculate-tax",
              "End": true
            }
          }
        },
        {
          "StartAt": "CalculateIncome",
          "States": {
            "CalculateIncome": {
              "Type": "Task",
              "Resource": "arn:aws:lambda:us-east-1:ACCOUNT:function:calculate-income",
              "End": true
            }
          }
        }
      ]
    },
    
    "StoreCompassData": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:ACCOUNT:function:store-compass-data",
      "Next": "NotifyCompletion"
    },
    
    "NotifyCompletion": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:ACCOUNT:function:notify-completion",
      "End": true
    },
    
    "HandleValidationError": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:ACCOUNT:function:handle-error",
      "End": true
    },
    
    "HandleExtractionError": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:ACCOUNT:function:handle-extraction-error",
      "Next": "NotifyFailure"
    },
    
    "NotifyFailure": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:us-east-1:ACCOUNT:function:notify-failure",
      "End": true
    }
  }
}
```

## Lambda Function Specifications

### 1. validate-compass-input
**Purpose**: Validate input parameters and check prerequisites
**Runtime**: Python 3.11
**Timeout**: 30 seconds
**Memory**: 512 MB
**Environment Variables**:
- `DATABASE_URL`
- `VALIDATION_RULES`

**Input**:
```json
{
  "client_id": "string",
  "meeting_id": "string",
  "trigger_type": "calendar|manual|refresh"
}
```

**Output**:
```json
{
  "validated": true,
  "client_info": {
    "redtail_id": "string",
    "orion_key": "string",
    "email": "string"
  }
}
```

### 2. extract-redtail-data
**Purpose**: Extract all 23 fields from Redtail CRM
**Runtime**: Python 3.11
**Timeout**: 120 seconds
**Memory**: 1024 MB
**Environment Variables**:
- `REDTAIL_API_KEY`
- `REDTAIL_USERNAME`
- `REDTAIL_PASSWORD`
- `SECRETS_MANAGER_ARN`

**Key Implementation**:
```python
import boto3
import requests
from typing import Dict, Any

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    # Get credentials from Secrets Manager
    secrets_client = boto3.client('secretsmanager')
    credentials = get_redtail_credentials(secrets_client)
    
    # Authenticate with Redtail
    redtail_client = RedtailClient(credentials)
    
    # Extract data for the 23 fields
    client_data = redtail_client.get_contact(event['client_info']['redtail_id'])
    
    # Map to our field structure
    mapped_data = {
        "client_name": f"{client_data['first_name']} {client_data['last_name']}",
        "spouse_name": client_data.get('spouse_name'),
        "client_dob": client_data.get('date_of_birth'),
        "spouse_dob": client_data.get('spouse_dob'),
        "phone": client_data['phones'][0]['number'] if client_data.get('phones') else None,
        "email": client_data['emails'][0]['address'] if client_data.get('emails') else None,
        # ... map remaining 17 fields
    }
    
    return {
        "source": "redtail",
        "data": mapped_data,
        "extraction_timestamp": datetime.now().isoformat()
    }
```

### 3. extract-orion-data
**Purpose**: Extract AUM total from Orion
**Runtime**: Python 3.11
**Timeout**: 60 seconds
**Memory**: 512 MB
**Environment Variables**:
- `ORION_CLIENT_ID`
- `ORION_CLIENT_SECRET`
- `SECRETS_MANAGER_ARN`

**Key Implementation**:
```python
def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    # OAuth2 authentication
    orion_client = OrionClient(get_orion_credentials())
    
    # Get portfolio value
    portfolio = orion_client.get_portfolio(event['client_info']['orion_key'])
    
    return {
        "source": "orion",
        "data": {
            "aum_total": portfolio['value']['total']
        },
        "extraction_timestamp": datetime.now().isoformat()
    }
```

### 4. consolidate-compass-data
**Purpose**: Merge data from all sources
**Runtime**: Python 3.11
**Timeout**: 30 seconds
**Memory**: 512 MB

**Input**: Array of extraction results
**Output**: Consolidated data object

### 5. calculate-rmd
**Purpose**: Calculate Required Minimum Distributions
**Runtime**: Python 3.11
**Timeout**: 30 seconds
**Memory**: 512 MB

**Key Implementation**:
```python
from calculations.rmd_calculator import RMDCalculator

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    calculator = RMDCalculator()
    
    # Extract required data
    client_dob = datetime.strptime(event['client_dob'], '%Y-%m-%d').date()
    accounts = event['accounts']
    
    # Calculate RMDs
    rmd_results = calculator.calculate_household_rmds(
        accounts=accounts,
        primary_birth_date=client_dob,
        spouse_birth_date=spouse_dob,
        calculation_year=datetime.now().year
    )
    
    return {
        "calculation_type": "rmd",
        "results": rmd_results
    }
```

### 6. calculate-tax
**Purpose**: Project taxes and analyze Roth conversions
**Runtime**: Python 3.11
**Timeout**: 30 seconds
**Memory**: 512 MB

### 7. calculate-income
**Purpose**: Analyze income adequacy and distribution strategy
**Runtime**: Python 3.11
**Timeout**: 30 seconds
**Memory**: 512 MB

### 8. store-compass-data
**Purpose**: Store consolidated and calculated data in PostgreSQL
**Runtime**: Python 3.11
**Timeout**: 30 seconds
**Memory**: 512 MB
**Environment Variables**:
- `DATABASE_URL`

**Key Implementation**:
```python
import psycopg2
import json

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    # Connect to PostgreSQL
    conn = psycopg2.connect(os.environ['DATABASE_URL'])
    
    # Store compass data
    compass_data = {
        "client_id": event['client_id'],
        "meeting_id": event['meeting_id'],
        "data": json.dumps(event['consolidated_data']),
        "source_snapshot": json.dumps(event['raw_data']),
        "calculations": json.dumps(event['calculations']),
        "status": "ready_for_review",
        "created_at": datetime.now()
    }
    
    # Insert into compass_v2 table
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO compass_v2 (client_id, meeting_id, data, source_snapshot, status, created_at)
        VALUES (%(client_id)s, %(meeting_id)s, %(data)s, %(source_snapshot)s, %(status)s, %(created_at)s)
        RETURNING compass_id
        """,
        compass_data
    )
    compass_id = cursor.fetchone()[0]
    conn.commit()
    
    return {
        "compass_id": str(compass_id),
        "status": "stored"
    }
```

### 9. notify-completion
**Purpose**: Send success notification
**Runtime**: Python 3.11
**Timeout**: 30 seconds
**Memory**: 256 MB

### 10. handle-error / handle-extraction-error
**Purpose**: Error handling and recovery
**Runtime**: Python 3.11
**Timeout**: 30 seconds
**Memory**: 256 MB

### 11. notify-failure
**Purpose**: Send failure notifications
**Runtime**: Python 3.11
**Timeout**: 30 seconds
**Memory**: 256 MB

## Trigger Mechanisms

### 1. Outlook Calendar Webhook
- Microsoft Graph API webhook subscription
- Triggers on meeting creation/update
- Invokes Step Function via API Gateway

### 2. EventBridge Polling
- Scheduled rule every 15 minutes
- Checks for new meetings in Redtail
- Invokes Step Function for new meetings

### 3. Manual Trigger
- API Gateway endpoint
- Authenticated with API key
- Invokes Step Function directly

## Infrastructure Requirements

### AWS Services
1. **Step Functions**: State machine orchestration
2. **Lambda**: Function execution
3. **Secrets Manager**: API credentials storage
4. **EventBridge**: Scheduled triggers
5. **API Gateway**: HTTP endpoints
6. **CloudWatch**: Logging and monitoring
7. **X-Ray**: Distributed tracing
8. **RDS (PostgreSQL)**: Data storage
9. **S3**: PDF storage

### IAM Roles and Policies
```yaml
StepFunctionsExecutionRole:
  Policies:
    - LambdaInvokeFunction
    - CloudWatchLogsWrite
    - XRayWrite

LambdaExecutionRole:
  Policies:
    - SecretsManagerRead
    - RDSDataAPI
    - S3ReadWrite
    - CloudWatchLogsWrite
    - XRayWrite
```

## Deployment Strategy

### Infrastructure as Code (Terraform)
```hcl
# Step Functions State Machine
resource "aws_sfn_state_machine" "compass_extraction" {
  name     = "compass-data-extraction"
  role_arn = aws_iam_role.step_functions_execution.arn
  
  definition = jsonencode({
    Comment = "Compass Data Extraction State Machine"
    StartAt = "ValidateInput"
    States  = {
      # ... state machine definition
    }
  })
}

# Lambda Functions
resource "aws_lambda_function" "extract_redtail" {
  function_name = "extract-redtail-data"
  runtime       = "python3.11"
  handler       = "handler.lambda_handler"
  timeout       = 120
  memory_size   = 1024
  
  environment {
    variables = {
      SECRETS_MANAGER_ARN = aws_secretsmanager_secret.redtail_credentials.arn
    }
  }
}

# EventBridge Rule
resource "aws_cloudwatch_event_rule" "compass_polling" {
  name                = "compass-polling"
  schedule_expression = "rate(15 minutes)"
}

resource "aws_cloudwatch_event_target" "compass_polling_target" {
  rule      = aws_cloudwatch_event_rule.compass_polling.name
  target_id = "StepFunctions"
  arn       = aws_sfn_state_machine.compass_extraction.arn
  role_arn  = aws_iam_role.events_invoke_sfn.arn
}
```

## Monitoring and Alerting

### CloudWatch Metrics
- Step Function execution duration
- Lambda function errors
- API rate limit hits
- Data extraction success/failure rates

### CloudWatch Alarms
```yaml
Alarms:
  - ExtractionFailureRate:
      MetricName: ExecutionsFailed
      Threshold: 2
      Period: 300
      
  - HighLatency:
      MetricName: ExecutionTime
      Threshold: 300000  # 5 minutes
      Period: 300
      
  - RateLimitExceeded:
      MetricName: RateLimitErrors
      Threshold: 5
      Period: 60
```

## Cost Estimation

### Monthly Cost (5-10 executions/day)
- **Step Functions**: ~$7.50 (300 executions × $0.025)
- **Lambda**: ~$2.00 (minimal compute time)
- **Secrets Manager**: $2.00 (4 secrets × $0.40 + API calls)
- **CloudWatch**: ~$5.00 (logs and metrics)
- **Total**: ~$16.50/month

### Comparison with Dagster
- Dagster on ECS: ~$100-150/month (always running)
- Step Functions: ~$17/month (on-demand)
- **Savings**: ~$85-130/month

## Migration Path from Dagster

### Phase 1: Lambda Function Development (Week 1-2)
1. Port extraction logic from Dagster assets
2. Create Lambda deployment packages
3. Unit test each Lambda function

### Phase 2: Step Functions Setup (Week 3)
1. Deploy state machine definition
2. Configure IAM roles and policies
3. Set up Secrets Manager

### Phase 3: Integration Testing (Week 4)
1. Test end-to-end flow with mock data
2. Test with real Redtail/Orion sandbox
3. Validate error handling

### Phase 4: Cutover (Week 5)
1. Deploy to production
2. Run parallel with Dagster for validation
3. Decommission Dagster infrastructure

## Security Considerations

### API Credentials
- Stored in AWS Secrets Manager
- Automatic rotation every 90 days
- Least privilege IAM policies

### Data Encryption
- In transit: TLS 1.2+
- At rest: AWS managed keys
- Database: RDS encryption enabled

### Audit Logging
- All Step Function executions logged
- API calls tracked in CloudWatch
- Data access audited

## Performance Targets

### Latency Requirements
- End-to-end: < 5 minutes
- Redtail extraction: < 2 minutes
- Orion extraction: < 1 minute
- Calculations: < 30 seconds
- Storage: < 10 seconds

### Reliability Targets
- Success rate: > 95%
- Retry success: > 99%
- Data accuracy: 100%

## Next Steps

1. **Immediate Actions**:
   - Set up AWS account and IAM roles
   - Create Lambda function templates
   - Define Step Functions state machine

2. **Development Priority**:
   - `extract-redtail-data` Lambda (most complex)
   - `calculate-rmd` Lambda (critical calculation)
   - `consolidate-compass-data` Lambda (data merging)

3. **Testing Strategy**:
   - Unit tests for each Lambda
   - Integration tests for state machine
   - End-to-end tests with mock data