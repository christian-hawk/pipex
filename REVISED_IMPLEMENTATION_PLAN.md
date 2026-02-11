# TAI-Evexia Revised Implementation Plan (Step Functions Architecture)

## Executive Summary
This revised plan incorporates AWS Step Functions + Lambda architecture as specified in ADD v3.1, replacing the Dagster approach. The implementation follows the 8 workstreams defined in Appendix A.

## Architecture Changes from Original Plan

### Out: Dagster ETL
- ❌ Dagster assets and jobs
- ❌ Always-running ECS Fargate instance
- ❌ Batch processing approach
- ❌ High monthly operational cost (~$150/month)

### In: Step Functions + Lambda
- ✅ Event-driven serverless architecture
- ✅ On-demand execution only
- ✅ Parallel data extraction
- ✅ Low operational cost (~$17/month)
- ✅ Better fault isolation and monitoring

## 8 Workstreams Implementation (Per Appendix A)

### Workstream 1: Discovery & Planning
**Duration**: 1 week (Completed)
**Status**: ✅ Done

**Deliverables**:
- [x] ADD v3.1 document review
- [x] Existing codebase analysis (evexia-dagster, evexia-demo)
- [x] Field mapping (77 fields documented)
- [x] API requirements documented
- [x] Step Functions architecture design

### Workstream 2: Contracts & Interface Design
**Duration**: 1 week
**Status**: 🔄 In Progress

**Tasks**:
1. **API Contracts** (2 days)
   - [ ] Define Lambda function interfaces
   - [ ] Document Step Functions state machine contract
   - [ ] Create API Gateway OpenAPI specification
   - [ ] Define database schemas (compass_v2 table)

2. **Frontend Interfaces** (3 days)
   - [ ] Update Angular service contracts
   - [ ] Define WebSocket interfaces for real-time updates
   - [ ] Create TypeScript models matching backend

**Key Files to Create**:
```typescript
// frontend/src/app/models/compass.model.ts
export interface CompassV2 {
  compassId: string;
  clientId: number;
  status: 'draft' | 'processing' | 'ready_for_review' | 'final';
  data: CompassData;
  sourceSnapshot: SourceData;
  calculations: CalculationResults;
  manualOverrides: Override[];
}

// frontend/src/app/services/step-functions.service.ts
export interface StepFunctionExecution {
  executionArn: string;
  status: 'RUNNING' | 'SUCCEEDED' | 'FAILED';
  startTime: Date;
  output?: any;
}
```

### Workstream 3: Infrastructure Setup
**Duration**: 1 week
**Status**: ⏳ Pending

**Week 1 Tasks**:
1. **AWS Account Setup** (Day 1)
   - [ ] Create AWS account/organization
   - [ ] Set up IAM roles and policies
   - [ ] Configure Secrets Manager
   - [ ] Set up CloudWatch logging

2. **Terraform Configuration** (Days 2-3)
   ```hcl
   # infrastructure/terraform/main.tf
   module "step_functions" {
     source = "./modules/step-functions"
     
     lambda_functions = [
       "validate-compass-input",
       "extract-redtail-data",
       "extract-orion-data",
       "consolidate-compass-data",
       "calculate-rmd",
       "calculate-tax",
       "calculate-income",
       "store-compass-data"
     ]
   }
   ```

3. **Database Setup** (Days 4-5)
   - [ ] RDS PostgreSQL instance
   - [ ] Run migrations for compass_v2 schema
   - [ ] Set up read replicas if needed
   - [ ] Configure backups

### Workstream 4: Frontend Development
**Duration**: 2 weeks
**Status**: ⏳ Pending

**Week 1: Core Components**
1. **Compass Creation Flow**
   - [ ] Update search-home component for Step Functions trigger
   - [ ] Add execution status monitoring
   - [ ] Implement WebSocket for real-time updates

2. **Field Mapping UI**
   - [ ] Create forms for all 77 fields
   - [ ] Group fields by section (Demographics, Accounts, etc.)
   - [ ] Add validation rules

**Week 2: Advanced Features**
1. **AI Topic Generation**
   - [ ] Integrate with Lambda function
   - [ ] Provider selection (OpenAI/Anthropic/Gemini)
   - [ ] Topic preview and editing

2. **PDF Generation**
   - [ ] Preview interface
   - [ ] Download functionality
   - [ ] S3 integration

### Workstream 5: Core Backend (Lambda Functions)
**Duration**: 2 weeks
**Status**: ⏳ Pending

**Week 1: Data Extraction Lambdas**

1. **extract-redtail-data** (3 days)
   ```python
   # backend/lambdas/extract_redtail/handler.py
   def lambda_handler(event, context):
       # Port from evexia-dagster/compass_etl/resources/redtail_client.py
       client = RedtailClient()
       data = client.extract_all_fields(event['client_id'])
       return map_to_compass_fields(data)
   ```

2. **extract-orion-data** (2 days)
   ```python
   # backend/lambdas/extract_orion/handler.py
   def lambda_handler(event, context):
       # Port from evexia-dagster/compass_etl/resources/orion_client.py
       client = OrionClient()
       portfolio = client.get_portfolio_value(event['orion_key'])
       return {"aum_total": portfolio['total']}
   ```

**Week 2: Calculation Lambdas**

1. **calculate-rmd** (2 days)
   - Port from `evexia-dagster/compass_etl/calculations/rmd_calculator.py`
   - SECURE Act 2.0 compliant
   - 10-year projections

2. **calculate-tax** (2 days)
   - Port from `evexia-dagster/compass_etl/calculations/tax_calculator.py`
   - Federal tax brackets 2024/2025
   - Roth conversion analysis

3. **calculate-income** (1 day)
   - Port from `evexia-dagster/compass_etl/calculations/income_calculator.py`
   - Distribution strategy
   - Income adequacy analysis

### Workstream 6: Integrations
**Duration**: 2 weeks
**Status**: ⏳ Pending

**Week 1: Primary Integrations**

1. **Redtail CRM** (3 days)
   - [ ] API authentication (dual auth)
   - [ ] Rate limiting (60 req/min)
   - [ ] Field extraction for 23 fields
   - [ ] Error handling and retries

2. **Orion Advisor** (2 days)
   - [ ] OAuth2 implementation
   - [ ] Token refresh mechanism
   - [ ] AUM data extraction

**Week 2: Secondary Integrations**

1. **Microsoft Graph (Outlook)** (2 days)
   - [ ] Webhook subscription setup
   - [ ] Calendar event parsing
   - [ ] Meeting trigger implementation

2. **AI Providers** (3 days)
   - [ ] OpenAI GPT-4 integration
   - [ ] Anthropic Claude integration
   - [ ] Google Gemini integration
   - [ ] Fallback mechanism

### Workstream 7: End-to-End Testing
**Duration**: 1 week
**Status**: ⏳ Pending

**Test Scenarios**:

1. **Happy Path Testing** (2 days)
   ```python
   # tests/e2e/test_happy_path.py
   def test_complete_compass_flow():
       # 1. Trigger Step Function
       execution = trigger_compass_extraction("garry-peters-id")
       
       # 2. Monitor execution
       assert wait_for_completion(execution) == "SUCCEEDED"
       
       # 3. Verify data in database
       compass = get_compass_by_id(execution.output['compass_id'])
       assert compass.status == "ready_for_review"
       assert len(compass.data) == 77  # All fields populated
   ```

2. **Error Handling** (2 days)
   - [ ] API timeout scenarios
   - [ ] Invalid client IDs
   - [ ] Rate limiting
   - [ ] Partial data availability

3. **Performance Testing** (1 day)
   - [ ] < 5 minute end-to-end
   - [ ] Parallel execution verification
   - [ ] Load testing (10 concurrent)

### Workstream 8: Documentation & Training
**Duration**: 1 week
**Status**: ⏳ Pending

**Deliverables**:

1. **User Guides** (2 days)
   - [ ] Compass creation walkthrough
   - [ ] Field descriptions and help text
   - [ ] Troubleshooting guide

2. **API Documentation** (2 days)
   - [ ] Lambda function specs
   - [ ] Step Functions state machine docs
   - [ ] API Gateway endpoints

3. **Operations Manual** (1 day)
   - [ ] Monitoring and alerting
   - [ ] Error recovery procedures
   - [ ] Cost optimization tips

## Migration Strategy from Existing Code

### Files to Port from evexia-dagster

| Source File | Target Lambda | Priority |
|------------|---------------|----------|
| `compass_etl/resources/redtail_client.py` | `extract-redtail-data` | HIGH |
| `compass_etl/resources/orion_client.py` | `extract-orion-data` | HIGH |
| `compass_etl/calculations/rmd_calculator.py` | `calculate-rmd` | HIGH |
| `compass_etl/calculations/tax_calculator.py` | `calculate-tax` | MEDIUM |
| `compass_etl/calculations/income_calculator.py` | `calculate-income` | MEDIUM |
| `compass_etl/calculations/compass_processor.py` | `consolidate-compass-data` | HIGH |
| `api/services/ai_topic_generator.py` | `generate-ai-topics` | LOW |

### Database Migration

```sql
-- migrations/001_create_compass_v2.sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE compass_v2 (
    id SERIAL PRIMARY KEY,
    compass_id UUID DEFAULT uuid_generate_v4(),
    client_id INTEGER NOT NULL,
    household_id VARCHAR(50),
    meeting_id VARCHAR(50),
    meeting_date DATE,
    
    -- Status tracking
    status VARCHAR(20) DEFAULT 'draft',
    trigger_type VARCHAR(20),
    step_function_execution_arn TEXT,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    created_by VARCHAR(100),
    finalized_at TIMESTAMP,
    finalized_by VARCHAR(100),
    
    -- Data storage (JSONB)
    data JSONB NOT NULL DEFAULT '{}',
    source_snapshot JSONB DEFAULT '{}',
    final_values JSONB DEFAULT '{}',
    calculations JSONB DEFAULT '{}',
    manual_overrides JSONB[] DEFAULT ARRAY[]::JSONB[],
    refresh_history JSONB[] DEFAULT ARRAY[]::JSONB[],
    
    -- PDF storage
    pdf_url TEXT,
    pdf_generated_at TIMESTAMP
);

CREATE INDEX idx_compass_client ON compass_v2(client_id);
CREATE INDEX idx_compass_status ON compass_v2(status);
CREATE INDEX idx_compass_execution ON compass_v2(step_function_execution_arn);
```

## Week-by-Week Execution Plan

### Week 1 (Current): Foundation
- [x] Architecture design (Step Functions)
- [ ] Complete interface contracts
- [ ] AWS account setup
- [ ] Begin Terraform configuration

### Week 2: Infrastructure & Lambda Development
- [ ] Complete Terraform deployment
- [ ] Develop extraction Lambdas (Redtail, Orion)
- [ ] Set up Step Functions state machine
- [ ] Database setup and migrations

### Week 3: Calculation Lambdas & Integration
- [ ] Port calculation engines (RMD, Tax, Income)
- [ ] Implement consolidation Lambda
- [ ] Test Step Functions orchestration
- [ ] Begin frontend updates

### Week 4: Frontend & API Gateway
- [ ] Complete frontend Step Functions integration
- [ ] Implement real-time status updates
- [ ] API Gateway configuration
- [ ] WebSocket implementation

### Week 5: AI & Advanced Features
- [ ] AI topic generation Lambda
- [ ] PDF generation with WeasyPrint
- [ ] S3 integration for storage
- [ ] Microsoft Graph webhook setup

### Week 6: Testing & Optimization
- [ ] End-to-end testing with Garry Peters data
- [ ] Performance optimization
- [ ] Error handling verification
- [ ] Load testing

### Week 7: Documentation & Training
- [ ] Complete user documentation
- [ ] API documentation
- [ ] Operations manual
- [ ] Team training sessions

### Week 8: Deployment & Migration
- [ ] Deploy to production
- [ ] Parallel run with Dagster
- [ ] Data validation
- [ ] Dagster decommission

## Success Metrics

### Technical Metrics
- **Extraction Time**: < 5 minutes end-to-end
- **Success Rate**: > 95% first attempt
- **Cost**: < $20/month operational
- **Availability**: 99.9% uptime

### Business Metrics
- **Automation Rate**: 58% (45/77 fields)
- **Preparation Time**: 30-45 minutes (from 2-3 hours)
- **Accuracy**: 100% for automated fields
- **User Satisfaction**: > 4.5/5 rating

## Risk Mitigation

| Risk | Mitigation | Contingency |
|------|------------|-------------|
| Redtail API changes | Version pinning, monitoring | Manual data entry UI |
| Lambda cold starts | Provisioned concurrency | Accept 10-15s delay |
| Step Functions complexity | Extensive testing | Simplify orchestration |
| Cost overrun | Budget alerts | Reduce Lambda memory |

## Immediate Next Steps (This Week)

1. **Today**:
   - [ ] Create AWS account
   - [ ] Set up IAM roles
   - [ ] Initialize Terraform project

2. **Tomorrow**:
   - [ ] Create first Lambda function template
   - [ ] Test Redtail API connectivity
   - [ ] Define Step Functions JSON

3. **Day 3**:
   - [ ] Deploy minimal Step Functions pipeline
   - [ ] Test with mock data
   - [ ] Validate orchestration

4. **Day 4-5**:
   - [ ] Port Redtail extraction logic
   - [ ] Implement error handling
   - [ ] Begin frontend updates

## Conclusion

This revised plan aligns with the ADD v3.1 architecture recommendation of using Step Functions + Lambda instead of Dagster. The serverless approach provides:

1. **Better cost efficiency** (~$17/month vs $150/month)
2. **Improved scalability** (automatic scaling)
3. **Enhanced monitoring** (native AWS CloudWatch/X-Ray)
4. **Simpler operations** (no infrastructure management)
5. **Faster deployment** (individual Lambda updates)

The 8-week timeline remains achievable with proper focus on the Lambda function development and Step Functions orchestration in the early weeks.