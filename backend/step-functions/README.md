# TAI-Evexia Step Functions Implementation

This directory contains the AWS Step Functions and Lambda implementation for TAI-Evexia Compass data extraction, replacing the Dagster ETL approach with a serverless, event-driven architecture.

## 🏗️ Architecture

```
┌─────────────────┐
│   API Gateway   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────┐     ┌──────────────┐
│ Step Functions  │────▶│   Redtail    │     │    Orion     │
│  State Machine  │     │   Lambda     │     │   Lambda     │
└────────┬────────┘     └──────────────┘     └──────────────┘
         │                      │                     │
         ▼                      └──────────┬──────────┘
┌─────────────────┐                       ▼
│  Consolidate    │              ┌──────────────┐
│     Lambda      │◀─────────────│  Parallel    │
└────────┬────────┘              │  Execution   │
         │                       └──────────────┘
         ▼
┌─────────────────┐
│   Calculate     │
│   RMD Lambda    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Store Data    │
│     Lambda      │
└─────────────────┘
```

## 📁 Directory Structure

```
step-functions/
├── template.yaml                 # SAM template (Infrastructure as Code)
├── deploy.sh                     # Deployment script
├── statemachine/
│   └── compass.asl.json         # Step Functions definition
├── functions/
│   ├── extract_redtail/         # Redtail extraction Lambda
│   │   ├── handler.py           # Extracts 23 fields from Redtail CRM
│   │   └── requirements.txt
│   ├── extract_orion/           # Orion extraction Lambda
│   │   ├── handler.py           # Extracts portfolio data from Orion
│   │   └── requirements.txt
│   ├── consolidate_data/        # Data consolidation Lambda
│   │   └── handler.py           # Merges data from all sources
│   ├── calculate_rmd/           # RMD calculation Lambda
│   │   └── handler.py           # SECURE Act 2.0 compliant calculations
│   └── store_data/              # Database storage Lambda
│       └── handler.py           # Stores in PostgreSQL
└── layers/
    └── common/                  # Shared libraries layer
        └── requirements.txt
```

## 🚀 Quick Start

### Prerequisites

1. **Install AWS CLI**
   ```bash
   brew install awscli
   aws configure
   ```

2. **Install SAM CLI**
   ```bash
   brew tap aws/tap
   brew install aws-sam-cli
   ```

3. **Configure AWS Credentials**
   ```bash
   aws configure
   # Enter your AWS Access Key ID
   # Enter your AWS Secret Access Key
   # Default region: us-east-1
   ```

### Deployment

**One-Command Deployment:**
```bash
./deploy.sh
```

This will:
1. Check prerequisites
2. Create S3 deployment bucket
3. Build Lambda functions
4. Deploy Step Functions and Lambdas
5. Output API endpoints and ARNs

**Environment-specific deployment:**
```bash
# Development
ENVIRONMENT=dev ./deploy.sh

# Staging
ENVIRONMENT=staging ./deploy.sh

# Production
ENVIRONMENT=prod ./deploy.sh
```

### Testing

**Test with mock data (Orion credentials not required):**
```bash
./deploy.sh test
```

**Manual test execution:**
```bash
# Get the State Machine ARN from deployment output
STATE_MACHINE_ARN="arn:aws:states:us-east-1:123456789:stateMachine:dev-compass-extraction"

# Start execution with test data
aws stepfunctions start-execution \
  --state-machine-arn $STATE_MACHINE_ARN \
  --input '{
    "client_id": "17796",
    "client_email": "garry.peters@outlook.com",
    "orion_key": "GP-001",
    "skip_orion": true,
    "meeting_id": "test-meeting-001"
  }'

# Check execution status
aws stepfunctions list-executions \
  --state-machine-arn $STATE_MACHINE_ARN \
  --max-items 1
```

## 🔧 Configuration

### API Credentials

Update the secrets in `template.yaml`:

```yaml
RedtailCredentials:
  SecretString: |
    {
      "api_key": "YOUR_REDTAIL_API_KEY",
      "username": "YOUR_REDTAIL_USERNAME",
      "password": "YOUR_REDTAIL_PASSWORD"
    }

OrionCredentials:
  SecretString: |
    {
      "client_id": "YOUR_ORION_CLIENT_ID",
      "client_secret": "YOUR_ORION_CLIENT_SECRET"
    }
```

Or update via AWS Console after deployment:
1. Go to AWS Secrets Manager
2. Find `dev-redtail-credentials` and `dev-orion-credentials`
3. Update with your actual credentials

### Database Configuration

For production, add your RDS connection:
```bash
aws secretsmanager create-secret \
  --name database-url \
  --secret-string "postgresql://user:pass@host/dbname"
```

## 📊 Lambda Functions

### 1. Extract Redtail Data (`extract_redtail`)
- **Purpose**: Extract 23 fields from Redtail CRM
- **Timeout**: 120 seconds
- **Memory**: 1024 MB
- **Input**:
  ```json
  {
    "client_id": "17796",
    "client_email": "garry.peters@outlook.com"
  }
  ```
- **Output**: 23 mapped fields + raw data

### 2. Extract Orion Data (`extract_orion`)
- **Purpose**: Extract portfolio data from Orion Advisor
- **Timeout**: 60 seconds
- **Memory**: 512 MB
- **Input**:
  ```json
  {
    "orion_key": "CLIENT-001",
    "skip_orion": false
  }
  ```
- **Output**: AUM, accounts, performance data

### 3. Consolidate Data (`consolidate_data`)
- **Purpose**: Merge data from all sources
- **Input**: Results from parallel extraction
- **Output**: Unified data structure with 77 fields

### 4. Calculate RMD (`calculate_rmd`)
- **Purpose**: Calculate Required Minimum Distributions
- **Features**:
  - SECURE Act 2.0 compliant
  - 10-year projections
  - Spouse calculations

### 5. Store Data (`store_data`)
- **Purpose**: Store in PostgreSQL
- **Output**: Compass ID for reference

## 📈 Monitoring

### CloudWatch Dashboard
```bash
# View Step Functions executions
aws stepfunctions list-executions \
  --state-machine-arn $STATE_MACHINE_ARN \
  --status-filter RUNNING

# View Lambda logs
aws logs tail /aws/lambda/dev-extract-redtail-data --follow
```

### X-Ray Tracing
Enabled by default for distributed tracing:
1. Go to AWS X-Ray Console
2. View Service Map
3. Analyze performance bottlenecks

## 💰 Cost Estimation

**Monthly costs for 10 executions/day:**
- Step Functions: ~$7.50
- Lambda Executions: ~$2.00
- Secrets Manager: ~$2.00
- CloudWatch Logs: ~$5.00
- **Total: ~$16.50/month**

Compare to Dagster: ~$150/month (90% cost reduction!)

## 🔄 Migration from Dagster

The Lambda functions are direct ports of:
- `evexia-dagster/compass_etl/resources/redtail_client.py` → `extract_redtail`
- `evexia-dagster/compass_etl/resources/orion_client.py` → `extract_orion`
- `evexia-dagster/compass_etl/calculations/rmd_calculator.py` → `calculate_rmd`
- `evexia-dagster/compass_etl/calculations/compass_processor.py` → `consolidate_data`

## 🧪 Local Testing

**Test Lambda locally with SAM:**
```bash
# Start local Lambda runtime
sam local start-lambda

# Test individual function
sam local invoke ExtractRedtailFunction -e events/test_redtail.json

# Test with docker
docker run -p 9000:8080 \
  -e REDTAIL_SECRET_ARN=test \
  extract-redtail:latest

# Invoke local container
curl -XPOST "http://localhost:9000/2015-03-31/functions/function/invocations" \
  -d '{"client_id":"17796"}'
```

## 🚨 Troubleshooting

### Common Issues

1. **Authentication Error**
   - Check Secrets Manager has correct credentials
   - Verify API keys are active

2. **Timeout Error**
   - Increase Lambda timeout in `template.yaml`
   - Check network connectivity

3. **Rate Limiting**
   - Step Functions automatically retries with exponential backoff
   - Adjust retry configuration in state machine

### Debug Commands
```bash
# Check deployment status
aws cloudformation describe-stack-events \
  --stack-name tai-evexia-compass-dev \
  --query 'StackEvents[?ResourceStatus==`CREATE_FAILED`]'

# View Lambda errors
aws logs filter-log-events \
  --log-group-name /aws/lambda/dev-extract-redtail-data \
  --filter-pattern ERROR

# Get execution history
aws stepfunctions get-execution-history \
  --execution-arn $EXECUTION_ARN
```

## 📚 Additional Resources

- [AWS Step Functions Documentation](https://docs.aws.amazon.com/step-functions/)
- [SAM CLI Documentation](https://docs.aws.amazon.com/serverless-application-model/)
- [Lambda Best Practices](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html)
- [Redtail API Documentation](https://api.redtailtechnology.com/crm/v1)

## 🤝 Team Collaboration

**Sharing with Team:**
1. Push this code to repository
2. Team members run: `./deploy.sh`
3. Share State Machine ARN for testing
4. Monitor executions in CloudWatch

**Environment Variables for Team:**
```bash
# Add to .env or shell profile
export STACK_NAME=tai-evexia-compass
export ENVIRONMENT=dev
export AWS_REGION=us-east-1
```

## 📝 Next Steps

1. **Add remaining Lambda functions:**
   - `calculate_tax`
   - `calculate_income`
   - `generate_ai_topics`
   - `generate_pdf`

2. **Integrate with Frontend:**
   - Update Angular services to trigger Step Functions
   - Implement WebSocket for real-time updates
   - Add status polling

3. **Production Setup:**
   - Configure VPC for RDS access
   - Set up monitoring alerts
   - Implement error notifications

---

**Questions?** Contact the team or refer to the [Implementation Accelerator](../../IMPLEMENTATION_ACCELERATOR.md) document.