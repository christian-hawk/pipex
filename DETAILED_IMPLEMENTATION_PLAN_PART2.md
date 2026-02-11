# TAI-Evexia Detailed Implementation Plan (Part 2)

## 6. AI Topic Generation

### 6.1 Implementation Details

```python
# From evexia-dagster/api/services/ai_topic_generator.py
class TopicGenerationService:
    """
    Generate meeting topics using AI based on client data
    
    Input fields required:
    - client_name: str
    - risk_tolerance: str
    - income_need_amount: float
    - annual_advisory_summary: str (manual)
    - estate_distribution_plan: str (manual)
    - portfolio_performance: Dict
    - recent_life_events: List[str]
    """
    
    PROMPT_TEMPLATE = """
    Generate two comprehensive meeting topics for {client_name}:
    1. Growth Department Review
    2. Income Department Review
    
    Client Context:
    - Risk Tolerance: {risk_tolerance}
    - Annual Income Need: ${income_need_amount:,.0f}
    - Portfolio Value: ${portfolio_value:,.0f}
    - Recent Performance: {performance_summary}
    - Life Events: {life_events}
    - Annual Advisory Summary: {annual_advisory_summary}
    - Estate Plan: {estate_distribution_plan}
    
    Return JSON with structure:
    {
        "topics": [
            {
                "title": "Growth Department Review",
                "discussion_points": [...],
                "recommendations": [...],
                "action_items": [...]
            },
            {
                "title": "Income Department Review",
                "discussion_points": [...],
                "recommendations": [...],
                "action_items": [...]
            }
        ]
    }
    """
```

### 6.2 Frontend Integration

```typescript
// app/src/app/features/compass/new-compass-step-2/new-compass-step-2.ts
async generateTopics() {
    const response = await this.compassApi.generateTopics({
        compassId: this.compassId,
        provider: 'openai', // or 'anthropic', 'gemini'
        includeContext: {
            portfolioPerformance: true,
            recentNotes: true,
            lifeEvents: true
        }
    });
    
    // Update form fields
    this.compassForm.patchValue({
        meeting_topics: response.topics.map(t => t.title).join('\n'),
        discussion_points: response.topics[0].discussion_points,
        action_items: response.topics.flatMap(t => t.action_items)
    });
}
```

## 7. Migration Tasks

### 7.1 Code Migration from evexia-dagster

```bash
# Files to migrate and their destinations

# 1. Redtail Client
SOURCE: evexia-dagster/compass_etl/resources/redtail_client.py
DEST: tai-evexia/backend/src/integrations/redtail_client.py
MODIFICATIONS:
- Remove Dagster decorators
- Add async/await patterns
- Integrate with FastAPI dependency injection

# 2. Orion Client  
SOURCE: evexia-dagster/compass_etl/resources/orion_client.py
DEST: tai-evexia/backend/src/integrations/orion_client.py
MODIFICATIONS:
- Convert to async
- Add token refresh mechanism
- Cache session tokens

# 3. RMD Calculator
SOURCE: evexia-dagster/compass_etl/calculations/rmd_calculator.py
DEST: tai-evexia/backend/src/calculations/rmd_calculator.py
MODIFICATIONS: None (pure Python, works as-is)

# 4. Tax Calculator
SOURCE: evexia-dagster/compass_etl/calculations/tax_calculator.py
DEST: tai-evexia/backend/src/calculations/tax_calculator.py
MODIFICATIONS: None

# 5. Income Calculator
SOURCE: evexia-dagster/compass_etl/calculations/income_calculator.py
DEST: tai-evexia/backend/src/calculations/income_calculator.py
MODIFICATIONS: None

# 6. Compass Processor
SOURCE: evexia-dagster/compass_etl/calculations/compass_processor.py
DEST: tai-evexia/backend/src/calculations/compass_processor.py
MODIFICATIONS:
- Remove Dagster dependencies
- Add FastAPI service integration

# 7. Data Models
SOURCE: evexia-dagster/api/models/compass_v1.py
DEST: tai-evexia/backend/src/models/compass.py
MODIFICATIONS:
- Merge V1 and V2 models
- Add JSONB fields per ADD spec

# 8. AI Topic Generator
SOURCE: evexia-dagster/api/services/ai_topic_generator.py
DEST: tai-evexia/backend/src/services/ai_topic_generator.py
MODIFICATIONS: Add error handling for missing API keys
```

### 7.2 Database Migration Scripts

```sql
-- Migration 001: Create base tables
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS compass_v2 (
    id SERIAL PRIMARY KEY,
    compass_id UUID DEFAULT uuid_generate_v4(),
    client_id INTEGER NOT NULL,
    household_id VARCHAR(50),
    meeting_id VARCHAR(50),
    meeting_date DATE,
    status VARCHAR(20) DEFAULT 'draft',
    trigger_type VARCHAR(20),
    version VARCHAR(50) DEFAULT 'v2.0',
    created_at TIMESTAMP DEFAULT NOW(),
    created_by VARCHAR(100),
    finalized_at TIMESTAMP,
    finalized_by VARCHAR(100),
    data JSONB NOT NULL DEFAULT '{}',
    source_snapshot JSONB DEFAULT '{}',
    final_values JSONB DEFAULT '{}',
    manual_overrides JSONB[] DEFAULT ARRAY[]::JSONB[],
    refresh_history JSONB[] DEFAULT ARRAY[]::JSONB[],
    pdf_url TEXT,
    pdf_generated_at TIMESTAMP
);

CREATE INDEX idx_compass_client ON compass_v2(client_id);
CREATE INDEX idx_compass_status ON compass_v2(status);
CREATE INDEX idx_compass_meeting ON compass_v2(meeting_date);

-- Migration 002: Household and client mapping
CREATE TABLE households (
    household_id VARCHAR(50) PRIMARY KEY,
    primary_client_id INTEGER NOT NULL,
    spouse_client_id INTEGER,
    household_name VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE external_clients (
    client_id SERIAL PRIMARY KEY,
    redtail_id VARCHAR(50) UNIQUE,
    orion_key VARCHAR(50),
    email VARCHAR(255),
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    date_of_birth DATE,
    sync_date TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_external_email ON external_clients(email);
CREATE INDEX idx_external_redtail ON external_clients(redtail_id);
```

## 8. Testing Strategy

### 8.1 Unit Tests Required

```python
# Test files needed in tai-evexia/backend/tests/

# 1. Integration tests
test_redtail_client.py
- test_authentication()
- test_get_contact()
- test_search_by_email()
- test_rate_limiting()

test_orion_client.py
- test_oauth_flow()
- test_get_portfolio()
- test_token_refresh()

# 2. Calculation tests
test_rmd_calculator.py
- test_rmd_age_determination()
- test_uniform_lifetime_table()
- test_household_rmds()
- test_ten_year_projection()

test_income_calculator.py
- test_income_years()
- test_withdrawal_rate()
- test_distribution_strategy()

# 3. Service tests
test_compass_service.py
- test_create_compass()
- test_refresh_data()
- test_finalize_compass()
- test_pdf_generation()

# 4. API endpoint tests
test_compass_endpoints.py
- test_create_endpoint()
- test_get_compass()
- test_update_fields()
- test_refresh_endpoint()
```

### 8.2 Test Data & Mocks

```python
# Mock data for Garry Peters (from evexia-dagster)
MOCK_GARRY_PETERS = {
    "redtail_id": "17796",
    "first_name": "Garry",
    "last_name": "Peters",
    "email": "garry.peters@outlook.com",
    "date_of_birth": "1958-03-15",
    "spouse_name": "Kathy Peters",
    "spouse_dob": "1960-07-22",
    "phone": "(555) 123-4567",
    "address": {
        "street": "123 Main Street",
        "city": "Anytown",
        "state": "CA",
        "zip": "90210"
    },
    "accounts": [
        {
            "account_id": "IRA-001",
            "account_name": "Garry Peters IRA",
            "account_type": "Traditional IRA",
            "balance": 847230.00,
            "qualified": True
        },
        {
            "account_id": "ROTH-001",
            "account_name": "Kathy Peters Roth IRA",
            "account_type": "Roth IRA",
            "balance": 215340.00,
            "qualified": True
        }
    ],
    "aum_total": 1062570.00,
    "annual_income_need": 150000,
    "risk_tolerance": "Moderate"
}
```

## 9. Specific Implementation Checklist

### Week 1: Foundation
- [ ] Set up PostgreSQL schema with migrations
- [ ] Port Redtail client from evexia-dagster
- [ ] Port Orion client from evexia-dagster
- [ ] Create CompassService with basic CRUD
- [ ] Implement `/api/v1/compass/create` endpoint
- [ ] Test with mock Garry Peters data

### Week 2: Calculations
- [ ] Port RMD calculator (with SECURE Act 2.0 rules)
- [ ] Port income calculator
- [ ] Port tax calculator
- [ ] Integrate calculations into CompassService
- [ ] Add `/api/v1/calculations/*` endpoints
- [ ] Create unit tests for all calculators

### Week 3: Data Integration
- [ ] Implement data_fetcher service
- [ ] Add caching layer (Redis optional)
- [ ] Create refresh mechanism
- [ ] Implement manual override tracking
- [ ] Add field validation with Pydantic
- [ ] Test with real Redtail data

### Week 4: Frontend Integration
- [ ] Update Angular services with real endpoints
- [ ] Map all 77 fields to form components
- [ ] Implement auto-save functionality
- [ ] Add refresh data UI
- [ ] Create field grouping per sections
- [ ] Test end-to-end flow

### Week 5: PDF & AI
- [ ] Integrate WeasyPrint for PDF generation
- [ ] Create PDF templates matching Compass format
- [ ] Set up S3 bucket and upload service
- [ ] Implement AI topic generation
- [ ] Add provider selection (OpenAI/Anthropic/Gemini)
- [ ] Test PDF generation and storage

### Week 6: AWS Infrastructure (Per ADD)
- [ ] Create Step Functions state machine
- [ ] Implement Lambda for Redtail extraction
- [ ] Implement Lambda for Orion extraction
- [ ] Create consolidation Lambda
- [ ] Add retry logic and error handling
- [ ] Set up EventBridge for polling trigger

### Week 7: Authentication & Security
- [ ] Implement JWT authentication
- [ ] Add refresh token mechanism
- [ ] Create role-based access (Admin, Strategist, Coach)
- [ ] Add audit logging
- [ ] Implement field-level permissions
- [ ] Set up Secrets Manager

### Week 8: Testing & Deployment
- [ ] Complete unit test coverage (>80%)
- [ ] Integration testing with real APIs
- [ ] Performance testing (< 30s extraction)
- [ ] Set up CI/CD pipeline
- [ ] Configure ECS Fargate
- [ ] Deploy to staging environment

## 10. Critical Assumptions to Validate

1. **Redtail API provides all 23 fields** - Verify field availability
2. **Orion data available via Redtail** - Test integration
3. **RMD calculations match IRS rules** - Validate with CPA
4. **PDF generation < 10 seconds** - Performance test
5. **S3 storage costs acceptable** - Calculate based on volume
6. **AI providers have sufficient context window** - Test with real data
7. **Step Functions cost < Dagster** - Cost comparison
8. **Frontend can handle 77 fields** - UX testing
9. **Manual overrides trackable** - Audit requirements
10. **30-45 minute target achievable** - Time studies

## 11. Risk Mitigation Updates

| Risk | Mitigation | Status |
|------|------------|--------|
| Redtail sandbox delays | Use mock data from evexia-dagster | ✅ Have mocks |
| Missing API fields | Manual entry with UI assistance | ⚠️ Need mapping |
| PDF generation slow | Background processing with queue | 📋 Plan B ready |
| AI API limits | Cache generated topics | 📋 Implement caching |
| Step Functions complexity | Start with FastAPI, migrate later | 📋 Phased approach |

## 12. Success Metrics Tracking

```python
# Metrics to implement
class CompassMetrics:
    def track_preparation_time(compass_id: str):
        """finalized_at - created_at"""
    
    def track_automation_rate(compass_id: str):
        """Count unedited fields / 45 automated fields"""
    
    def track_manual_overrides(compass_id: str):
        """len(manual_overrides) per compass"""
    
    def track_refresh_usage(compass_id: str):
        """len(refresh_history) per compass"""
    
    def track_error_rate():
        """Failed API calls / total calls"""
```

## Next Immediate Actions

1. **Today**: 
   - Create database migrations
   - Set up development environment
   - Port Redtail client

2. **Tomorrow**:
   - Implement CompassService
   - Create first API endpoint
   - Test with mock data

3. **This Week**:
   - Complete core CRUD operations
   - Port all calculators
   - Begin frontend integration

The system is designed to achieve 58% automation (45/77 fields) with a target preparation time of 30-45 minutes, down from the current 2-3 hours.