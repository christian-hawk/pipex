# Evexia Wealth Project Context Overview

## Project Summary
This is the Evexia Wealth TAI (TeammateAI) integration project for automating the generation of Compass 1.0 and 2.0 documents. The system integrates data from multiple third-party APIs (Redtail CRM, Orion Advisor) to prepare client meeting materials and financial planning documents.

## Recent Work Context

### 1. Project Recovery
- The project was initially lost due to iCloud sync issues but was successfully recovered from PyCharm local caches
- All files have been restored to `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/`
- The codebase has been pushed to GitHub: https://github.com/lemonadestand-xyz/evexia-dagster

### 2. Architecture Components

#### Backend Systems
1. **evexia-dagster/** - ETL Pipeline (Dagster-based)
   - Fetches data from Redtail CRM and Orion Advisor APIs
   - Stores raw API responses in MongoDB
   - PostgreSQL for structured data storage
   - Python 3.14 with async support

2. **API Server** (FastAPI at localhost:8000)
   - REST endpoints for client search, household data, meetings
   - Integrates with PostgreSQL for client data
   - Endpoints include:
     - `/api/search/search` - Search clients by email
     - `/api/clients/search` - Alternative search endpoint
     - `/api/households/{id}/meetings` - Get meetings for household

3. **evexia-demo/** - Frontend React Application (Vite + TypeScript)
   - Running at localhost:8081
   - Client search interface
   - Household management
   - Compass document workflow

### 3. Key Task: Compass Document Analysis for Garry Peters

#### Client Information
- **Name**: Garry & Kathy Peters
- **Email**: garry.petersgpeters@outlook.com
- **Redtail ID**: 17796 (confirmed exists in Redtail)
- **Status**: Not currently in local database

#### Document Analysis Performed
1. **Reviewed Compass 2.0 PDF** (`~/Downloads/evexia-demo/compass-2-peters-g.pdf`)
   - Contains comprehensive financial planning document
   - Includes sections: Executive Summary, Cash Flow, Income Planning, Risk Management, Investments, Estate Planning

2. **Attempted to Review Mapping Document** (`~/Downloads/compass-2-mappings.xlsx`)
   - Excel file requires conversion to be readable
   - Contains field mappings between APIs and Compass documents

#### Data Source Analysis (In Progress)

**API Data Available (from Redtail/Orion):**
- Client demographics (name, DOB, contact info)
- Account values and holdings
- Transaction history
- Meeting/activity records
- Notes and documents

**Computed Fields:**
- Total AUM (sum of account values)
- Asset allocation percentages
- Risk scores
- Performance metrics
- Cash flow projections

**Manual Input Required:**
- Goals and objectives
- Risk tolerance assessments
- Estate planning details
- Insurance information
- Tax planning strategies
- Personal preferences

### 4. Current System Status

#### Working Components
- PostgreSQL database with client data schema
- MongoDB for raw API response storage
- Dagster pipeline for ETL operations
- FastAPI server with search endpoints
- React frontend with client search UI

#### Issues Encountered
1. **API Connection**: Garry Peters not found in local database despite existing in Redtail (ID: 17796)
2. **Frontend Error**: Fixed missing axios dependency and incorrect API URL configuration
3. **Search Functionality**: Now working but needs real client data populated

### 5. Next Steps Required

1. **Import Garry Peters Data**:
   - Use Redtail API to fetch client ID 17796
   - Import into PostgreSQL database
   - Sync with Orion for account data

2. **Complete Field Mapping Analysis**:
   - Convert Excel mapping file to readable format
   - Document which fields come from which sources
   - Identify gaps requiring manual input

3. **Generate Draft Compass 2.0**:
   - Use real API data (not mocked)
   - Add reasonable manual inputs for demonstration
   - Create markdown version for review

4. **System Integration**:
   - Ensure all API endpoints are properly configured
   - Set up proper environment variables
   - Test end-to-end workflow

## Environment Configuration

### Required Services
- PostgreSQL: `postgresql://christophercampbell@localhost/compass_etl`
- MongoDB: `mongodb://localhost:27017/compass_etl`
- FastAPI: http://localhost:8000
- React App: http://localhost:8081

### API Credentials Needed
- Redtail API Key and UserKey
- Orion client credentials
- Database connection strings

## Development Commands

### Backend (evexia-dagster)
```bash
cd evexia-dagster
source venv/bin/activate
dagster dev -m compass_etl
```

### API Server
```bash
cd api
uvicorn main:app --reload --port 8000
```

### Frontend (evexia-demo)
```bash
cd evexia-demo
npm run dev
```

## Key Files and Locations
- Project Root: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/`
- Claude Session Save: `~/Downloads/evexia-work-saved.txt`
- Compass PDF: `~/Downloads/evexia-demo/compass-2-peters-g.pdf`
- Mapping File: `~/Downloads/compass-2-mappings.xlsx`
- GitHub Repo: https://github.com/lemonadestand-xyz/evexia-dagster

## Technical Stack
- **Backend**: Python 3.14, Dagster, FastAPI, SQLAlchemy
- **Frontend**: React, TypeScript, Vite, TailwindCSS
- **Databases**: PostgreSQL, MongoDB
- **APIs**: Redtail CRM, Orion Advisor
- **Infrastructure**: Docker (for databases), Git for version control

## Critical Context for Continuation
The main objective is to demonstrate that we can generate Compass 1.0 and 2.0 documents using a combination of:
1. Real data from Redtail/Orion APIs (not mocked)
2. Computed fields based on API data
3. Manual inputs for fields not available from APIs

The system should clearly document which fields come from which sources and provide a working prototype that can generate these documents for real clients like Garry Peters.