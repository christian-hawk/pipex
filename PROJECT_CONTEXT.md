# Tai-Evexia GCP Demo - Project Context

**Last Updated**: 2026-02-08
**Status**: Production-ready, all migrations complete
**Primary Repository**: tai-evexia-gcp-demo (this repo)

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Recent Migration (Feb 2026)](#recent-migration-feb-2026)
4. [Key Features](#key-features)
5. [Technology Stack](#technology-stack)
6. [Data Flow & Integrations](#data-flow--integrations)
7. [Critical Files Reference](#critical-files-reference)
8. [Database Schema](#database-schema)
9. [API Endpoints](#api-endpoints)
10. [Testing & Development](#testing--development)
11. [Enhanced Compass Features](#enhanced-compass-features)
12. [Known Patterns & Conventions](#known-patterns--conventions)
13. [Common Tasks](#common-tasks)
14. [Troubleshooting](#troubleshooting)

---

## Project Overview

**Tai-Evexia** is a financial planning platform that generates AI-powered "Compass" documents for wealth management advisors. The system integrates with Redtail CRM and Orion portfolio management to create comprehensive client review documents.

### What is a Compass?

A **Compass** is a comprehensive financial planning document generated for client meetings that includes:
- Household and client demographics
- Portfolio analysis and account details
- Financial calculations (RMD, tax estimates, retirement projections)
- AI-generated discussion topics
- Meeting metadata and notes
- Account beneficiary information
- Client relationship history

### Primary Use Case

**Workflow**:
1. Advisor schedules a client meeting in Redtail CRM
2. System fetches client data from Redtail (demographics, contact info)
3. System fetches portfolio data from Orion (accounts, balances, beneficiaries)
4. Backend generates compass document with AI-suggested topics
5. Advisor reviews compass in web UI before meeting
6. Compass can be exported to Excel for client presentation
7. Post-meeting notes are saved back to the compass

---

## Architecture

### High-Level Overview

```
┌─────────────────┐
│  Redtail CRM    │ ← Contact data, activities, meetings
└────────┬────────┘
         │
         ├─────────────────────────────────────┐
         │                                     │
         ▼                                     ▼
┌─────────────────┐                  ┌─────────────────┐
│   Orion API     │                  │  AWS Lambda     │
│  (Portfolio)    │                  │ Step Functions  │
└────────┬────────┘                  └────────┬────────┘
         │                                     │
         │                                     │
         ▼                                     ▼
┌──────────────────────────────────────────────────────┐
│          FastAPI Backend (Python)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────┐ │
│  │   Services   │  │ Entity       │  │ Compass    │ │
│  │   - Redtail  │  │ Resolver     │  │ Generator  │ │
│  │   - Orion    │  │              │  │            │ │
│  │   - AI Topics│  │              │  │            │ │
│  └──────────────┘  └──────────────┘  └────────────┘ │
└────────────────────────┬─────────────────────────────┘
                         │
                         ▼
                  ┌─────────────┐
                  │ PostgreSQL  │
                  │  (evexia)   │
                  └─────────────┘
                         │
                         ▼
                  ┌─────────────┐
                  │  Angular    │
                  │  Frontend   │
                  └─────────────┘
```

### Deployment Architecture

- **Local Development**: Docker Compose (postgres, backend, frontend)
- **Production**: Google Cloud Run (containerized FastAPI)
- **Database**: Cloud SQL PostgreSQL (production) / Local PostgreSQL (dev)
- **Pipeline**: AWS Step Functions (orchestrates Redtail + Orion data fetching)

---

## Recent Migration (Feb 2026)

### What Happened

We successfully migrated all functionality from `tai-evexia` repository to `tai-evexia-gcp-demo`:

**Status**: ✅ Complete - tai-evexia is no longer needed for development

### Issues Resolved

1. **CRM Activities Endpoint 404**
   - Missing router registration in `backend/src/api/v1/router.py`
   - Added: `crm`, `team_members`, `compass_stepfunctions` routers
   - Now working: `/api/v1/crm/activities/{id}`

2. **Calculations Endpoint 404**
   - Missing GET endpoint for discovery
   - Added: `GET /api/v1/calculations/` listing all 5 calculation types
   - All calculations now accessible and documented

3. **Enhanced Fields Integration (Sections 2 & 3)**
   - Updated `entity_resolver.py` to handle new metadata fields
   - **Section 2 (Orion)**: account_type, is_qualified, beneficiaries
   - **Section 3 (Redtail)**: client_since, referral_source, meeting_series, meeting_agenda, meeting_location
   - Complete data flow from APIs → database → compass payload

### Verification

All endpoints tested and working:
- ✅ Health, households, activities, CRM, calculations
- ✅ Compass CRUD operations
- ✅ Topic generation (template-based)
- ✅ Excel export
- ✅ Enhanced fields in compass payload

---

## Key Features

### 1. Compass Document Generation

**Core functionality**: Create comprehensive financial planning documents

**Features**:
- Real-time data fetching from Redtail + Orion
- Database-backed storage with snapshots
- Auto-save functionality (PATCH updates)
- Excel export with 150+ mapped fields
- Version tracking via compass snapshots

### 2. Financial Calculations

**5 Core Calculations**:
1. **RMD** (Required Minimum Distribution) - IRS-compliant for retirement accounts
2. **Tax Estimation** - Federal, state, FICA calculations
3. **Retirement Projection** - Savings goals and withdrawal planning
4. **Net Worth** - Asset categorization and tracking
5. **Investment Growth** - Compound interest projections with year-by-year breakdown

**Endpoint**: `/api/v1/calculations/` (GET for list, POST for each calculation)

### 3. AI Topic Generation

**Status**: Infrastructure complete, template-based implementation active

**Modes**:
- **Template Mode** (current): Intelligent rule-based topic generation
- **AI Mode** (ready): OpenAI/Anthropic/Gemini integration (needs API keys)

**Topics Generated**:
- Income planning discussions
- Tax optimization strategies
- Estate planning updates
- Investment allocation reviews
- Retirement readiness assessments

### 4. Enhanced Compass Fields (NEW - Feb 2026)

**Section 2: Account Data from Orion**
- `account_type`: IRA, Roth IRA, 401k, Brokerage, etc.
- `is_qualified`: Tax-advantaged account flag
- `beneficiaries`: Structured beneficiary data with share percentages
- `beneficiaries_text`: Human-readable beneficiary description

**Section 3: Household & Meeting Metadata from Redtail**
- `client_since`: Date client relationship began
- `referral_source`: How client was referred
- `meeting_series`: Recurring meeting type (Annual Review, Quarterly Check-in)
- `meeting_agenda`: Meeting description/notes from Redtail activity
- `meeting_location`: Meeting location (e.g., "zoom - remote", "Office - Conference Room A")

---

## Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **ORM**: SQLAlchemy 2.0
- **Database**: PostgreSQL 16
- **API Clients**: httpx (async HTTP)
- **Excel Generation**: openpyxl
- **Validation**: Pydantic v2

### Frontend
- **Framework**: Angular 17
- **UI Components**: Custom component library
- **State Management**: Services + RxJS
- **Build**: Angular CLI with Webpack

### Infrastructure
- **Containerization**: Docker + Docker Compose
- **Cloud**: Google Cloud Run (production)
- **Database**: Cloud SQL PostgreSQL (production)
- **Pipeline**: AWS Step Functions + Lambda
- **CI/CD**: GitHub Actions

### External Integrations
- **Redtail CRM**: REST API for contacts, activities, households
- **Orion**: REST API for portfolio data, accounts, beneficiaries
- **AI Providers** (ready): OpenAI, Anthropic, Google Gemini

---

## Data Flow & Integrations

### Compass Creation Flow

```
1. User Request
   └─> POST /api/v1/compass {"activityId": "108722"}
        │
        ▼
2. Activity Lookup
   ├─> If UUID → Look up by meeting_id
   └─> If not UUID → Look up by external_event_id
        │
        ▼
3. Data Fetching (Step Functions or Direct)
   ├─> Redtail API
   │   ├─> Contact details (client_since, referral_source)
   │   ├─> Activity details (meeting_series, agenda, location)
   │   └─> Demographics (names, DOB, contact info)
   │
   └─> Orion API
       ├─> Account details (account_type, qualified status)
       ├─> Account balances and positions
       └─> Beneficiaries (orion_key, share_percentage)
        │
        ▼
4. Entity Resolution (entity_resolver.py)
   ├─> resolve_person_from_redtail()
   ├─> resolve_spouse()
   ├─> resolve_household() ← NEW: accepts client_since, referral_source
   ├─> resolve_accounts() ← NEW: handles account_type, beneficiaries
   └─> resolve_meeting() ← NEW: accepts meeting_series, agenda, location
        │
        ▼
5. Database Persistence
   ├─> external_data.persons
   ├─> external_data.households ← NEW: client_since, referral_source
   ├─> external_data.household_members
   ├─> external_data.accounts ← NEW: account_type, is_qualified
   ├─> external_data.account_beneficiaries ← NEW: structured beneficiaries
   └─> external_data.meetings ← NEW: meeting_series, agenda, location
        │
        ▼
6. Compass Assembly (compass.py)
   ├─> assemble_compass_payload(db, meeting)
   ├─> Joins all related data
   └─> Returns complete JSON payload
        │
        ▼
7. Snapshot Creation
   └─> compass.compass_snapshots (versioned document)
        │
        ▼
8. Response to Frontend
   └─> Full compass JSON with all enhanced fields
```

### Redtail Data Flow

```
Redtail CRM API
    │
    ├─> GET /contacts/{id}
    │   └─> Returns: UDFs (client_since, referral_source)
    │
    └─> GET /activities/{id}
        └─> Returns: location, description (agenda), recurring info (series)
             │
             ▼
        consolidated_data = {
            "demographics": {
                "client_since": "2020-01-15",
                "referral_source": "Existing Client Referral"
            },
            "meeting": {
                "series": "Annual Review",
                "agenda": "Review portfolio...",
                "location": "zoom - remote"
            }
        }
             │
             ▼
        entity_resolver.persist_extraction_results()
             │
             ▼
        PostgreSQL (households.client_since, meetings.meeting_series, etc.)
             │
             ▼
        Compass Payload
```

### Orion Data Flow

```
Orion API
    │
    ├─> GET /accounts/{id}
    │   └─> Returns: account_type, qualified, beneficiaries_text
    │
    └─> GET /accounts/{id}/beneficiaries
        └─> Returns: [{orion_key, share_percentage}, ...]
             │
             ▼
        accounts_data = [{
            "account_id": "12345",
            "account_type": "IRA",
            "qualified": true,
            "beneficiaries": [
                {"orion_key": "GP-001", "share_percentage": 100}
            ]
        }]
             │
             ▼
        entity_resolver.resolve_accounts()
             │
             ▼
        PostgreSQL (accounts.account_type, account_beneficiaries.share_pct)
             │
             ▼
        Compass Payload
```

---

## Critical Files Reference

### Backend Core

| File | Purpose | Key Functions |
|------|---------|--------------|
| `src/api/v1/router.py` | Main API router registration | Registers all endpoint routers |
| `src/api/v1/endpoints/compass.py` | Compass CRUD operations | create, read, update, export |
| `src/api/v1/endpoints/calculations.py` | Financial calculations | RMD, tax, retirement, networth, investment |
| `src/api/v1/endpoints/crm.py` | Redtail activity validation | Fetch activity details, format for compass |
| `src/services/entity_resolver.py` | **CRITICAL** - Data persistence | All resolve_* functions, persist_extraction_results |
| `src/services/compass.py` | Compass assembly | assemble_compass_payload(), format output |
| `src/services/redtail_service.py` | Redtail API client | get_contact(), get_activities() |
| `src/services/orion_service.py` | Orion API client | get_accounts(), get_beneficiaries() |
| `src/services/excel_export_service.py` | Excel generation | Flatten compass data, map to cells |
| `src/services/computed_fields_service.py` | Computed fields calculator | Calculate totals, balances, etc. |

### Database Models

| File | Tables | Purpose |
|------|--------|---------|
| `src/db/models/external_data/households.py` | households | Household metadata (NEW: client_since, referral_source) |
| `src/db/models/external_data/persons.py` | persons | Individual client data |
| `src/db/models/external_data/household_members.py` | household_members | Links persons to households |
| `src/db/models/external_data/accounts.py` | accounts | Account data (NEW: account_type, is_qualified) |
| `src/db/models/external_data/account_beneficiaries.py` | account_beneficiaries | **NEW** - Beneficiary relationships |
| `src/db/models/external_data/meetings.py` | meetings | Meeting metadata (NEW: meeting_series, agenda, location) |
| `src/db/models/compass/snapshots.py` | compass_snapshots | Versioned compass documents |

### Frontend Core

| File | Purpose |
|------|---------|
| `app/src/app/features/compass/compass.api.ts` | Compass API client |
| `app/src/app/features/compass/document-editor/` | Compass editor UI component |
| `app/src/app/features/compass/new-compass-step-4/` | Step 4 of compass creation |
| `app/src/app/features/households/household-card/` | Household display component |

### Configuration

| File | Purpose |
|------|---------|
| `docker-compose.yml` | Local development services |
| `backend/.env` | Environment variables (local) |
| `backend/.env.secrets` | Sensitive credentials (gitignored) |
| `backend/.env.orion` | Orion-specific config |
| `backend/pyproject.toml` | Python dependencies (Poetry) |

### Documentation

| File | Purpose |
|------|---------|
| `MIGRATION_COMPLETE.md` | Migration summary from tai-evexia |
| `REDTAIL_ORION_INTEGRATION.md` | Enhanced fields data flow |
| `CALCULATIONS_VERIFICATION.md` | All calculation endpoints |
| `LOCAL_TESTING_GUIDE.md` | Test clients and endpoints |
| `PROJECT_CONTEXT.md` | **THIS FILE** - Complete project context |

---

## Database Schema

### Key Tables (external_data schema)

#### households
```sql
CREATE TABLE external_data.households (
    household_id UUID PRIMARY KEY,
    redtail_household_id VARCHAR,  -- Redtail contact ID
    name VARCHAR,
    net_worth DECIMAL,
    primary_phone VARCHAR,
    primary_email VARCHAR,
    address_street VARCHAR,
    address_city VARCHAR,
    address_state VARCHAR,
    address_zip VARCHAR,
    primary_residence_value DECIMAL,
    risk_tolerance VARCHAR,
    client_since DATE,              -- NEW: Client relationship start
    referral_source VARCHAR,        -- NEW: How client was referred
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

#### persons
```sql
CREATE TABLE external_data.persons (
    person_id UUID PRIMARY KEY,
    redtail_id VARCHAR,             -- Redtail contact ID
    orion_key VARCHAR,              -- Orion client key
    first_name VARCHAR,
    last_name VARCHAR,
    dob DATE,
    email VARCHAR,
    phone VARCHAR,
    tax_sensitive_udf BOOLEAN,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

#### accounts
```sql
CREATE TABLE external_data.accounts (
    account_id UUID PRIMARY KEY,
    external_account_id VARCHAR,    -- Orion account ID
    household_id UUID REFERENCES households,
    owner_id UUID REFERENCES persons,
    name VARCHAR,
    balance DECIMAL,
    account_type VARCHAR,           -- NEW: IRA, Roth IRA, 401k, etc.
    is_qualified BOOLEAN,           -- NEW: Tax-advantaged flag
    beneficiaries_text TEXT,        -- NEW: Human-readable beneficiaries
    cumulative_distributions DECIMAL,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

#### account_beneficiaries (NEW)
```sql
CREATE TABLE external_data.account_beneficiaries (
    account_id UUID REFERENCES accounts,
    person_id UUID REFERENCES persons,
    share_pct DECIMAL,              -- Percentage share (e.g., 100.00)
    PRIMARY KEY (account_id, person_id)
);
```

#### meetings
```sql
CREATE TABLE external_data.meetings (
    meeting_id UUID PRIMARY KEY,
    household_id UUID REFERENCES households,
    external_event_id VARCHAR,      -- Redtail activity ID (NOT UUID)
    meeting_date DATE,
    meeting_type VARCHAR,
    meeting_series VARCHAR,         -- NEW: Annual Review, Quarterly, etc.
    meeting_agenda TEXT,            -- NEW: Meeting description/notes
    meeting_location VARCHAR,       -- NEW: zoom, office, etc.
    team_notes TEXT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

### Important ID Patterns

**CRITICAL**: Database uses **suffixed IDs**, not just `id`:
- `household_id` (not `id`)
- `person_id` (not `id`)
- `meeting_id` (not `id`)
- `account_id` (not `id`)

**External IDs**:
- `redtail_household_id` - Redtail contact ID (string, not UUID)
- `redtail_id` - Redtail person ID (string)
- `orion_key` - Orion client key (string)
- `external_account_id` - Orion account ID (string)
- `external_event_id` - Redtail activity ID (string, stored in meetings table)

---

## API Endpoints

### Compass Operations

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/compass` | Create new compass from activityId |
| GET | `/api/v1/compass/{id}` | Retrieve compass by meeting_id or report_id |
| GET | `/api/v1/compass` | List all compass documents (with filters) |
| PATCH | `/api/v1/compass/{id}/fields` | Auto-save field updates |
| GET | `/api/v1/compass/{id}/export/excel` | Download Excel export |

### Calculations

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/v1/calculations/` | List all available calculations |
| POST | `/api/v1/calculations/rmd` | Calculate RMD |
| POST | `/api/v1/calculations/tax` | Calculate tax estimates |
| POST | `/api/v1/calculations/retirement` | Calculate retirement projections |
| POST | `/api/v1/calculations/networth` | Calculate net worth |
| POST | `/api/v1/calculations/investment-growth` | Calculate investment growth |

### CRM & Redtail

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/v1/crm/activities/{id}` | Validate Redtail activity exists |
| GET | `/api/v1/crm/activities/{id}/compass-data` | Get activity formatted for compass |
| GET | `/api/v1/households` | List households from Redtail |

### Topics & AI

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/topics/generate` | Generate discussion topics (template or AI) |
| GET | `/api/v1/topics/departments/list` | List topic departments |
| GET | `/api/v1/topics/templates/department/{dept}` | Get templates for department |

### Utility

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/v1/health` | Health check |
| GET | `/api/v1/team-members/lookup` | Look up team member by name |
| GET | `/docs` | Swagger API documentation |

---

## Testing & Development

### Test Clients

#### 1. Peters Household (Primary Test Client)
**Compass ID**: `7062d9bc-b3ee-478e-b94f-f086731dafb5`

**Details**:
- Garry Peters (garry.peters@outlook.com) - Redtail: 17796
- Kathy Peters (kathy.peters@email.com)
- Net Worth: $1,062,570
- Has ALL enhanced fields populated

**Accounts**:
- Garry Peters IRA: $847,230 (IRA, Qualified, Beneficiary: Kathy 100%)
- Kathy Peters Roth IRA: $215,340 (Roth IRA, Qualified, Beneficiaries: Garry 50%, Children Trust 50%)

**Meeting Metadata**:
- Series: "Annual Review"
- Agenda: "Review portfolio performance, discuss RMD strategy, update estate plan beneficiaries"
- Location: "Evexia Wealth Office - Conference Room A"

**Client Metadata**:
- Client Since: 2020-01-15
- Referral Source: "Existing Client Referral"

#### 2. Paula Bakovka (Activity-Based Testing)
**Redtail Contact**: 17452
**Activity**: 108722 - "Annual Review with Jessica"

**Use for**:
- Testing CRM integration
- Activity-based compass creation
- Meeting location: "zoom - remote"

### Quick Test Commands

```bash
# View Peters compass with enhanced fields
curl -s http://localhost:8000/api/v1/compass/7062d9bc-b3ee-478e-b94f-f086731dafb5 | jq '{
  household: .household.name,
  clientSince: .household.contactInfo.clientSince,
  meetingSeries: .meeting.meetingSeries,
  accounts: .household.accounts | map({name, type: .accountType, qualified: .isQualified})
}'

# Test Paula Bakovka activity
curl -s http://localhost:8000/api/v1/crm/activities/108722 | jq .activity

# Test RMD calculation
curl -X POST http://localhost:8000/api/v1/calculations/rmd \
  -H "Content-Type: application/json" \
  -d '{"client_dob":"1950-05-15","qualified_balance":500000}' | jq .

# List all calculations
curl -s http://localhost:8000/api/v1/calculations/ | jq '.calculations[].name'
```

### Running Locally

```bash
# Start all services
cd /path/to/tai-evexia-gcp-demo
docker-compose up -d

# Check service status
docker-compose ps

# View backend logs
docker logs tai-evexia-gcp-backend -f

# Access services
# Backend: http://localhost:8000
# Frontend: http://localhost:4200 (or check docker logs)
# API Docs: http://localhost:8000/docs
# Database: localhost:5432 (user: user, db: evexia, password: apppwd)
```

### Database Access

```bash
# Connect to PostgreSQL
docker exec -it tai-evexia-gcp-postgres psql -U user -d evexia

# Check tables
\dt external_data.*

# View households
SELECT household_id, name, client_since, referral_source FROM external_data.households;

# View accounts with types
SELECT name, account_type, is_qualified, balance FROM external_data.accounts;

# View beneficiaries
SELECT a.name, p.first_name, p.last_name, ab.share_pct
FROM external_data.account_beneficiaries ab
JOIN external_data.accounts a ON ab.account_id = a.account_id
JOIN external_data.persons p ON ab.person_id = p.person_id;
```

---

## Enhanced Compass Features

### Section 2: Account Data (Orion Integration)

**What Changed**:
- Added `account_type` field (IRA, Roth IRA, 401k, Brokerage, etc.)
- Added `is_qualified` boolean (tax-advantaged status)
- Added structured `beneficiaries` array with share percentages
- Added `beneficiaries_text` for human-readable descriptions

**Data Source**: Orion API
- `GET /accounts/{id}` → account_type, qualified, beneficiaries_text
- `GET /accounts/{id}/beneficiaries` → structured beneficiary data

**Database Storage**:
- `accounts.account_type` (VARCHAR)
- `accounts.is_qualified` (BOOLEAN)
- `accounts.beneficiaries_text` (TEXT)
- `account_beneficiaries` table (many-to-many with persons)

**Compass Payload**:
```json
{
  "household": {
    "accounts": [
      {
        "name": "Garry Peters IRA",
        "balance": 847230,
        "accountType": "IRA",
        "isQualified": true,
        "beneficiariesText": "Kathy Peters (100%)",
        "beneficiaries": [
          {
            "name": "Kathy Peters",
            "sharePercentage": 100,
            "personId": "uuid..."
          }
        ]
      }
    ]
  }
}
```

### Section 3: Household & Meeting Metadata (Redtail Integration)

**What Changed**:

**Household Metadata**:
- Added `client_since` (DATE) - When client relationship began
- Added `referral_source` (VARCHAR) - How client was referred

**Meeting Metadata**:
- Added `meeting_series` (VARCHAR) - Recurring meeting type
- Added `meeting_agenda` (TEXT) - Meeting description/notes
- Added `meeting_location` (VARCHAR) - Where meeting takes place

**Data Source**: Redtail API
- `GET /contacts/{id}` → UDFs (client_since, referral_source)
- `GET /activities/{id}` → location, description (agenda), recurring series

**Database Storage**:
- `households.client_since` (DATE)
- `households.referral_source` (VARCHAR)
- `meetings.meeting_series` (VARCHAR)
- `meetings.meeting_agenda` (TEXT)
- `meetings.meeting_location` (VARCHAR)

**Compass Payload**:
```json
{
  "household": {
    "contactInfo": {
      "clientSince": "2020-01-15",
      "referralSource": "Existing Client Referral"
    }
  },
  "meeting": {
    "meetingSeries": "Annual Review",
    "agenda": "Review portfolio performance, discuss RMD strategy...",
    "location": "Evexia Wealth Office - Conference Room A"
  }
}
```

---

## Known Patterns & Conventions

### Entity Resolver Pattern

**Purpose**: Idempotent data persistence from external APIs to database

**Key Functions** (all in `entity_resolver.py`):

```python
# Person resolution
resolve_person_from_redtail(db, redtail_contact_id, demographics)
resolve_spouse(db, demographics, household_id, primary_redtail_id)

# Household resolution
resolve_household(
    db, redtail_contact_id, household_name,
    net_worth=None, phone=None, email=None, address=None,
    primary_residence_value=None, risk_tolerance=None,
    client_since=None,        # NEW
    referral_source=None      # NEW
)

# Account resolution
resolve_accounts(db, orion_accounts, household_id, owner_id)
# Handles: account_type, is_qualified, beneficiaries, beneficiaries_text

# Meeting resolution
resolve_meeting(
    db, household_id, meeting_id_str=None,
    meeting_type="review",
    meeting_series=None,      # NEW
    meeting_agenda=None,      # NEW
    meeting_location=None     # NEW
)

# Full pipeline
persist_extraction_results(
    db, consolidated_data,
    redtail_contact_id=None,
    meeting_id_str=None,
    rmd_calculations=None
)
```

**Upsert Pattern**: All functions use "lookup by external ID, create if missing, update if found"

### Compass Creation Patterns

**Pattern 1**: Create from Activity ID (Redtail)
```python
POST /api/v1/compass
{
  "activityId": "108722"  # Redtail activity ID (not UUID)
}
```

**Lookup Logic**:
1. If activityId is UUID → `meetings.meeting_id = activityId`
2. If activityId is NOT UUID → `meetings.external_event_id = activityId`
3. If not found → 404 error

**Pattern 2**: Direct compass retrieval
```python
GET /api/v1/compass/{id}
```
- `id` can be `meeting_id` or `report_id` (compass_snapshots table)

### Auto-Save Pattern

**Frontend sends PATCH requests** as user edits:
```python
PATCH /api/v1/compass/{id}/fields
{
  "teamNotes": "Updated notes...",
  "customField1": "value"
}
```

**Backend merges** into existing payload (no overwrite of entire document)

---

## Common Tasks

### Add a New Calculation Type

1. **Add endpoint** in `backend/src/api/v1/endpoints/calculations.py`:
```python
@router.post("/my-calculation")
async def calculate_my_thing(request: MyCalcRequest) -> MyCalcResponse:
    # Implementation
    return result
```

2. **Update discovery endpoint** in same file:
```python
@router.get("/")
async def list_calculations():
    # Add to calculations array
    {
        "name": "my-calculation",
        "endpoint": "/api/v1/calculations/my-calculation",
        ...
    }
```

3. **Test**:
```bash
curl -X POST http://localhost:8000/api/v1/calculations/my-calculation \
  -H "Content-Type: application/json" \
  -d '{"param": "value"}' | jq .
```

### Add a New Enhanced Field

1. **Update database model** (e.g., `households.py`):
```python
class Household(Base):
    __tablename__ = "households"
    __table_args__ = {"schema": "external_data"}

    new_field: Mapped[str] = mapped_column(String, nullable=True)
```

2. **Run migration**:
```sql
ALTER TABLE external_data.households ADD COLUMN new_field VARCHAR;
```

3. **Update entity resolver** (`entity_resolver.py`):
```python
def resolve_household(
    db: Session,
    ...,
    new_field: str | None = None,  # Add parameter
) -> Household:
    household = Household(
        ...,
        new_field=new_field,  # Add to creation
    )

    # Add to update logic
    if new_field:
        household.new_field = new_field
```

4. **Update persist_extraction_results**:
```python
new_field = demographics.get("new_field")
household = resolve_household(
    db, ...,
    new_field=new_field
)
```

5. **Update compass assembly** (`compass.py`):
```python
def assemble_compass_payload(db, meeting):
    return {
        "household": {
            "newField": household.new_field,  # Add to payload
            ...
        }
    }
```

### Debug Data Flow

**Trace a field from Redtail → Compass**:

1. **Check Redtail response**:
```bash
curl https://api.redtailtechnology.com/contacts/17796 \
  -H "Authorization: Userkeyblah" | jq '.UDFs'
```

2. **Check consolidated_data** (Lambda output or direct call):
```python
# In entity_resolver.py, add logging:
logger.info(f"Demographics: {demographics}")
```

3. **Check database**:
```sql
SELECT client_since, referral_source FROM external_data.households WHERE redtail_household_id = '17796';
```

4. **Check compass payload**:
```bash
curl http://localhost:8000/api/v1/compass/{id} | jq '.household.contactInfo'
```

---

## Troubleshooting

### Common Errors

#### 1. "404 Not Found" on endpoint that should exist

**Cause**: Router not registered in `backend/src/api/v1/router.py`

**Fix**:
```python
# Add import
from src.api.v1.endpoints import my_endpoint

# Add registration
router.include_router(my_endpoint.router, tags=["my-tag"])
```

#### 2. "Column does not exist" in PostgreSQL

**Cause**: Database schema not migrated or wrong column name

**Debug**:
```bash
# Check actual column names
docker exec tai-evexia-gcp-postgres psql -U user -d evexia -c "\d external_data.households"
```

**Important**: Remember suffixed IDs (`household_id` not `id`)

#### 3. "Meeting not found" when creating compass

**Cause**: Database not populated for that activity ID

**Fix**: Check if meeting exists:
```sql
SELECT * FROM external_data.meetings WHERE external_event_id = '108722';
```

If missing, run test data script:
```bash
docker exec -i tai-evexia-gcp-postgres psql -U user -d evexia < backend/create_test_data.sql
```

#### 4. Containers not healthy

**Check logs**:
```bash
docker logs tai-evexia-gcp-backend
docker logs tai-evexia-gcp-postgres
```

**Common fixes**:
```bash
# Restart backend
docker-compose restart backend

# Full rebuild
docker-compose down
docker-compose up -d --build
```

#### 5. "Port already allocated"

**Cause**: Another container using same port

**Fix**:
```bash
# Find process on port 8000
lsof -ti:8000 | xargs kill -9

# Or check for old containers
docker ps -a | grep evexia
docker rm -f <container_id>
```

### Debugging Tools

```bash
# View all environment variables in backend
docker exec tai-evexia-gcp-backend env | grep -E "REDTAIL|ORION|OPENAI"

# Test database connection
docker exec tai-evexia-gcp-postgres psql -U user -d evexia -c "SELECT version();"

# Check backend health
curl http://localhost:8000/api/v1/health

# View API documentation
open http://localhost:8000/docs

# Monitor backend logs in real-time
docker logs tai-evexia-gcp-backend -f --tail 100

# Execute SQL from file
docker exec -i tai-evexia-gcp-postgres psql -U user -d evexia < my_script.sql
```

---

## Next Steps / TODO

### Infrastructure Complete ✅
- All enhanced fields integrated
- Entity resolver updated
- Database schema ready
- Compass payload includes new fields

### Awaiting Configuration ⚠️

1. **Redtail UDF Mapping**
   - Ensure Redtail contacts have UDFs: `client_since`, `referral_source`
   - Or map from alternative fields (categories, notes)

2. **Redtail Activity Fields**
   - Ensure activities include: `location`, `description` (agenda), recurring series

3. **Orion Account Details**
   - Verify API returns: `account_type`, `qualified`, `beneficiaries`

4. **AI API Keys** (for topic generation)
   - Add to `.env.secrets`: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`

5. **Data Fetcher Updates**
   - Update Lambda functions to extract new fields
   - Ensure `consolidated_data` includes all metadata

---

## Quick Reference

### Container Names
- Backend: `tai-evexia-gcp-backend`
- Frontend: `tai-evexia-gcp-frontend`
- Database: `tai-evexia-gcp-postgres`

### Ports
- Backend API: 8000
- Frontend: 4200 (or check logs)
- PostgreSQL: 5432

### Database Connection
- Host: localhost
- Port: 5432
- Database: evexia
- User: user
- Password: apppwd

### Test Compass ID
`7062d9bc-b3ee-478e-b94f-f086731dafb5` (Peters Household)

### Key Environment Variables
```bash
# Redtail
REDTAIL_API_KEY=
REDTAIL_USERNAME=
REDTAIL_PASSWORD=

# Orion
ORION_API_KEY=
ORION_BASE_URL=

# AI (optional)
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
```

---

## Additional Resources

- **API Documentation**: http://localhost:8000/docs
- **Migration Summary**: `MIGRATION_COMPLETE.md`
- **Enhanced Fields**: `REDTAIL_ORION_INTEGRATION.md`
- **Calculations**: `CALCULATIONS_VERIFICATION.md`
- **Testing Guide**: `LOCAL_TESTING_GUIDE.md`

---

**Last Updated**: 2026-02-08
**Repository**: tai-evexia-gcp-demo
**Status**: Production-ready, all core features working
