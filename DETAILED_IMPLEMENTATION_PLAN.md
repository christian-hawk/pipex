# TAI-Evexia Detailed Implementation Plan

## Table of Contents
1. [Data Models & Schema Changes](#1-data-models--schema-changes)
2. [API Keys & External Integrations](#2-api-keys--external-integrations)
3. [Calculation Engines](#3-calculation-engines)
4. [Backend Services Architecture](#4-backend-services-architecture)
5. [Frontend-Backend Integration Map](#5-frontend-backend-integration-map)
6. [AI Topic Generation](#6-ai-topic-generation)
7. [Migration Tasks](#7-migration-tasks)
8. [Testing Strategy](#8-testing-strategy)

---

## 1. Data Models & Schema Changes

### 1.1 PostgreSQL Schema (From evexia-dagster)

```sql
-- Main compass table
CREATE TABLE compass_v2 (
    id SERIAL PRIMARY KEY,
    compass_id UUID DEFAULT gen_random_uuid(),
    client_id INTEGER NOT NULL,
    household_id VARCHAR(50),
    meeting_id VARCHAR(50),
    meeting_date DATE,
    
    -- Status tracking
    status VARCHAR(20) DEFAULT 'draft', -- draft, ready_for_review, final
    trigger_type VARCHAR(20), -- calendar, manual, refresh
    
    -- Version control
    version VARCHAR(50) DEFAULT 'v2.0',
    created_at TIMESTAMP DEFAULT NOW(),
    created_by VARCHAR(100),
    finalized_at TIMESTAMP,
    finalized_by VARCHAR(100),
    
    -- Data storage (JSONB as per ADD)
    data JSONB NOT NULL,
    source_snapshot JSONB, -- Original API values
    final_values JSONB, -- After manual edits
    manual_overrides JSONB[], -- Track changes
    refresh_history JSONB[], -- Track refreshes
    
    -- PDF storage
    pdf_url TEXT,
    pdf_generated_at TIMESTAMP
);

-- Household mapping
CREATE TABLE households (
    household_id VARCHAR(50) PRIMARY KEY,
    primary_client_id INTEGER,
    spouse_client_id INTEGER,
    household_name VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Client mapping (from Redtail/Orion)
CREATE TABLE external_clients (
    client_id SERIAL PRIMARY KEY,
    redtail_id VARCHAR(50) UNIQUE,
    orion_key VARCHAR(50),
    email VARCHAR(255),
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    sync_date TIMESTAMP
);
```

### 1.2 Compass Data Structure (77 Fields)

```python
COMPASS_FIELD_MAPPING = {
    # REDTAIL CRM (23 fields)
    "redtail": {
        "client_name": "contacts.first_name + last_name",
        "spouse_name": "contacts.spouse_name",
        "client_dob": "contacts.date_of_birth",
        "spouse_dob": "contacts.spouse_dob",
        "phone": "contacts.phones[0].number",
        "email": "contacts.emails[0].address",
        "address": "contacts.addresses[0]",
        "emergency_contact": "contacts.important_information.emergency_contact",
        "trusted_contact": "contacts.important_information.trusted_contact",
        "poa_financial": "contacts.important_information.poa_financial",
        "poa_healthcare": "contacts.important_information.poa_healthcare",
        "beneficiaries": "contacts.important_information.beneficiaries",
        "estate_docs_location": "contacts.important_information.estate_docs",
        "cpa_name": "contacts.professionals.cpa",
        "attorney_name": "contacts.professionals.attorney",
        "insurance_agent": "contacts.professionals.insurance",
        "last_review_date": "contacts.servicing.last_review",
        "next_review_date": "contacts.servicing.next_review",
        "notes": "contacts.notes[0].text",
        "tags": "contacts.tag_memberships",
        "category": "contacts.category",
        "status": "contacts.status.name",
        "client_since": "contacts.client_since"
    },
    
    # CALCULATED FIELDS (7 fields)
    "calculated": {
        "client_age": "calculate_age(client_dob)",
        "spouse_age": "calculate_age(spouse_dob)",
        "income_years": "total_assets / annual_income_need",
        "ten_year_withdrawal_rate": "(annual_income_need * 10) / total_assets * 100",
        "rmd_amount": "calculate_rmd(qualified_balance, age)",
        "rmd_monthly": "rmd_amount / 12",
        "years_to_rmd": "max(0, rmd_age - current_age)"
    },
    
    # STATIC LINKS (15 fields)
    "static": {
        "social_security_url": "https://www.ssa.gov/myaccount/",
        "medicare_url": "https://www.medicare.gov/account/login",
        "irs_url": "https://www.irs.gov/payments",
        "schwab_url": "https://client.schwab.com/",
        "fidelity_url": "https://digital.fidelity.com/",
        "vanguard_url": "https://investor.vanguard.com/",
        "estate_planning_guide": "internal://docs/estate-planning-guide.pdf",
        "tax_planning_guide": "internal://docs/tax-planning-guide.pdf",
        "rmd_calculator": "internal://tools/rmd-calculator",
        "insurance_review": "internal://tools/insurance-review",
        "beneficiary_checklist": "internal://docs/beneficiary-checklist.pdf",
        "trusted_contact_form": "internal://forms/trusted-contact.pdf",
        "poa_template": "internal://forms/poa-template.pdf",
        "investment_policy": "internal://docs/investment-policy.pdf",
        "fee_schedule": "internal://docs/fee-schedule.pdf"
    },
    
    # ORION (1 field via Redtail integration)
    "orion": {
        "aum_total": "portfolio.value.total"
    },
    
    # SCHWAB (4 fields - Manual in MVP)
    "schwab": {
        "trusted_contact_schwab": "MANUAL_CHECKBOX",
        "trusted_contacts_list": "MANUAL_TEXT",
        "poa_on_file_schwab": "MANUAL_CHECKBOX", 
        "beneficiaries_schwab": "MANUAL_TEXT_WITH_VERIFICATION"
    },
    
    # PERMANENT MANUAL (19 fields)
    "manual": {
        "annual_advisory_summary": "TEXT_AREA",
        "estate_distribution_plan": "TEXT_AREA",
        "wealth_journey_status": "DROPDOWN[Discovery,Proposal,Board,Focus1-6,Annual]",
        "income_need_amount": "CURRENCY",
        "income_need_monthly": "CURRENCY",
        "risk_tolerance": "DROPDOWN[Conservative,Moderate,Aggressive]",
        "time_horizon": "TEXT",
        "liquidity_needs": "TEXT",
        "tax_situation": "TEXT_AREA",
        "charitable_goals": "TEXT_AREA",
        "family_situation": "TEXT_AREA",
        "health_concerns": "TEXT_AREA",
        "goals_priorities": "TEXT_AREA",
        "meeting_topics": "TEXT_AREA",
        "action_items": "TEXT_AREA",
        "advisor_notes": "TEXT_AREA",
        "client_concerns": "TEXT_AREA",
        "opportunities_identified": "TEXT_AREA",
        "next_steps": "TEXT_AREA"
    },
    
    # TBD FIELDS (8 fields - Manual for now)
    "tbd": {
        "monday_com_status": "TBD",
        "outlook_calendar_link": "TBD",
        "client_portal_access": "TBD",
        "document_vault_status": "TBD",
        "e_delivery_enrolled": "TBD",
        "privacy_preferences": "TBD",
        "communication_preferences": "TBD",
        "referral_source": "TBD"
    }
}
```

## 2. API Keys & External Integrations

### 2.1 Required Environment Variables

```bash
# Redtail CRM (Production)
REDTAIL_API_KEY=62888bde-f4db-49b4-92f4-f3c739e5f646
REDTAIL_USERNAME=TeammateAI
REDTAIL_PASSWORD=TeammateAI#2025
REDTAIL_USER_TOKEN=  # Obtained via auth endpoint

# Orion Advisor
ORION_CLIENT_ID=
ORION_CLIENT_SECRET=
ORION_API_TOKEN=  # Session token
ORION_BASE_URL=https://api.orionadvisor.com

# Schwab (Future)
SCHWAB_CLIENT_ID=
SCHWAB_CLIENT_SECRET=
SCHWAB_ACCOUNT_NUMBER=

# AI Providers (for topic generation)
OPENAI_API_KEY=  # For GPT-4
ANTHROPIC_API_KEY=  # For Claude
GEMINI_API_KEY=  # For Gemini Pro

# AWS Services
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_REGION=us-east-1
S3_BUCKET_NAME=evexia-compass-pdfs

# Database
DATABASE_URL=postgresql://user:pass@localhost/evexia
REDIS_URL=redis://localhost:6379  # Optional for caching

# Microsoft Graph (Outlook Integration)
GRAPH_CLIENT_ID=
GRAPH_CLIENT_SECRET=
GRAPH_TENANT_ID=
GRAPH_REDIRECT_URI=

# Monday.com (Future)
MONDAY_API_KEY=
MONDAY_BOARD_ID=
```

### 2.2 API Integration Details

#### Redtail CRM API
- **Base URL**: https://api.redtailtechnology.com/crm/v1/
- **Auth**: Dual auth (API Key + UserKey)
- **Rate Limit**: 60 requests/minute
- **Key Endpoints**:
  - `/contacts/{id}` - Client details
  - `/contacts/search` - Search by email
  - `/contacts/{id}/accounts` - Client accounts
  - `/contacts/{id}/notes` - Client notes
  - `/contacts/{id}/activities` - Meetings/tasks
  - `/contacts/{id}/important_information` - UDFs

#### Orion Advisor API
- **Base URL**: https://api.orionadvisor.com/api/v2/
- **Auth**: OAuth2 with JWT
- **Key Endpoints**:
  - `/Clients/{id}` - Client profile
  - `/Portfolio/Accounts` - Account values
  - `/Portfolio/Performance` - Returns data

## 3. Calculation Engines

### 3.1 RMD Calculator (SECURE Act 2.0 Compliant)

```python
class RMDCalculator:
    """
    Required fields:
    - birth_date: datetime
    - account_balances: Dict[account_id, balance]
    - account_types: Dict[account_id, type]  # IRA, 401k, etc
    
    Calculations:
    1. Determine RMD age (73 for 1951-1959, 75 for 1960+)
    2. Use IRS Uniform Lifetime Table
    3. Calculate per account and total
    4. Project 10-year RMDs
    """
    
    UNIFORM_LIFETIME_TABLE = {
        73: 26.5, 74: 25.5, 75: 24.6, 76: 23.7,
        77: 22.9, 78: 22.0, 79: 21.1, 80: 20.2,
        # ... full table
    }
```

### 3.2 Income Calculator

```python
class IncomeCalculator:
    """
    Required fields:
    - total_assets: float
    - annual_income_need: float
    - current_age: int
    - retirement_age: int
    
    Calculations:
    1. Income Years = total_assets / annual_income_need
    2. Withdrawal Rate = (annual_income_need / total_assets) * 100
    3. Safe Withdrawal Analysis (4% rule)
    4. Income sources breakdown
    """
```

### 3.3 Tax Calculator

```python
class TaxCalculator:
    """
    Required fields:
    - filing_status: str
    - income_sources: Dict
    - deductions: Dict
    
    Calculations:
    1. Federal tax brackets (2024/2025)
    2. Standard deductions
    3. Capital gains rates
    4. State tax (if applicable)
    """
```

### 3.4 Age Calculator

```python
def calculate_age(birth_date: date, as_of_date: date = None) -> int:
    """Calculate age as of specific date (default: today)"""
    as_of = as_of_date or date.today()
    return as_of.year - birth_date.year - (
        (as_of.month, as_of.day) < (birth_date.month, birth_date.day)
    )
```

## 4. Backend Services Architecture

### 4.1 Service Layer Structure

```python
backend/
├── src/
│   ├── services/
│   │   ├── compass_service.py       # Main business logic
│   │   ├── data_fetcher.py         # API integration layer
│   │   ├── calculation_engine.py    # All calculations
│   │   ├── pdf_generator.py        # WeasyPrint integration
│   │   └── ai_topic_generator.py   # AI integration
│   ├── integrations/
│   │   ├── redtail_client.py       # Port from evexia-dagster
│   │   ├── orion_client.py         # Port from evexia-dagster
│   │   ├── schwab_client.py        # Future
│   │   └── graph_client.py         # Outlook integration
│   └── calculations/
│       ├── rmd_calculator.py       # Port from evexia-dagster
│       ├── income_calculator.py    # Port from evexia-dagster
│       ├── tax_calculator.py       # Port from evexia-dagster
│       └── compass_processor.py    # Orchestrator
```

### 4.2 CompassService Implementation

```python
class CompassService:
    """Main service orchestrating Compass operations"""
    
    async def create_compass(
        self,
        client_id: int,
        meeting_date: date,
        trigger_type: str = "manual"
    ) -> CompassV2:
        """
        1. Fetch client data from Redtail
        2. Fetch account data from Orion
        3. Run calculations
        4. Store in database
        5. Return compass object
        """
        
    async def refresh_data(
        self,
        compass_id: str
    ) -> Dict[str, Any]:
        """
        1. Re-fetch from APIs
        2. Compare with existing
        3. Return deltas
        4. Update source_snapshot
        """
        
    async def finalize_compass(
        self,
        compass_id: str,
        final_values: Dict
    ) -> str:
        """
        1. Update final_values
        2. Generate PDF
        3. Upload to S3
        4. Mark as finalized
        5. Return PDF URL
        """
```

## 5. Frontend-Backend Integration Map

### 5.1 API Endpoints Required

```typescript
// Backend endpoints needed
const API_ENDPOINTS = {
    // Authentication
    'POST /api/v1/auth/login': 'Login user',
    'POST /api/v1/auth/refresh': 'Refresh token',
    'POST /api/v1/auth/logout': 'Logout user',
    
    // Client/Household Search
    'GET /api/v1/clients/search?email={email}': 'Search by email',
    'GET /api/v1/households/{id}': 'Get household details',
    'GET /api/v1/households/{id}/meetings': 'Get meetings',
    
    // Compass CRUD
    'POST /api/v1/compass/create': 'Create new compass',
    'GET /api/v1/compass/{id}': 'Get compass data',
    'PUT /api/v1/compass/{id}': 'Update compass fields',
    'POST /api/v1/compass/{id}/refresh': 'Refresh API data',
    'POST /api/v1/compass/{id}/finalize': 'Generate PDF',
    'GET /api/v1/compass/{id}/pdf': 'Download PDF',
    'GET /api/v1/compass/history?client_id={id}': 'Get history',
    
    // AI Features
    'POST /api/v1/ai/generate-topics': 'Generate meeting topics',
    'POST /api/v1/ai/analyze-portfolio': 'AI portfolio analysis',
    
    // Calculations
    'POST /api/v1/calculations/rmd': 'Calculate RMDs',
    'POST /api/v1/calculations/tax': 'Tax projections',
    'POST /api/v1/calculations/income': 'Income analysis'
};
```

### 5.2 Frontend Component Mapping

```typescript
// Component to API mapping
const COMPONENT_API_MAP = {
    // app/src/app/features/households/search-home
    'SearchHome': [
        'GET /api/v1/clients/search',
        'GET /api/v1/households/{id}'
    ],
    
    // app/src/app/features/compass/new-compass-step-1
    'NewCompassStep1': [
        'GET /api/v1/households/{id}/meetings',
        'POST /api/v1/compass/create'
    ],
    
    // app/src/app/features/compass/new-compass-step-2
    'NewCompassStep2': [
        'GET /api/v1/compass/{id}',
        'POST /api/v1/compass/{id}/refresh',
        'POST /api/v1/ai/generate-topics'
    ],
    
    // app/src/app/features/compass/new-compass-step-3
    'NewCompassStep3': [
        'PUT /api/v1/compass/{id}',
        'POST /api/v1/compass/{id}/finalize'
    ],
    
    // app/src/app/features/compass/document-editor/*
    'DocumentEditor': {
        'ClientInfo': 'Demographics section',
        'TaxInfo': 'Tax planning section',
        'EstateInfo': 'Estate planning section',
        'IncomeDepar