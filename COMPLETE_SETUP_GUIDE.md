# Complete Setup Guide - tai-evexia Project

**Last Updated**: February 8, 2026
**Branch**: `feat/excel-export-implementation`
**Status**: ✅ Ready for deployment on any computer

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Reference Materials](#reference-materials)
3. [Prerequisites](#prerequisites)
4. [Initial Setup](#initial-setup)
5. [Running the Application](#running-the-application)
6. [Testing Excel Export](#testing-excel-export)
7. [Development Workflow](#development-workflow)
8. [Troubleshooting](#troubleshooting)
9. [Architecture Overview](#architecture-overview)

---

## Overview

This project implements the tai-evexia Compass system with comprehensive Excel export functionality. The implementation was developed by migrating from the evexia-dagster reference implementation to a modern FastAPI + Angular stack.

### What's Implemented

✅ **Backend (Python FastAPI)**
- Compass CRUD API endpoints
- Excel export with 6 professional sheets
- Database integration (PostgreSQL)
- Auto-save functionality
- Field calculation engine

✅ **Frontend (Angular)**
- Multi-step Compass creation wizard
- Real-time auto-save
- Excel export with blob handling
- Responsive UI

✅ **Excel Export Features**
- Executive Summary - Client profile, portfolio overview, key metrics
- Portfolio Details - Account breakdowns and allocations
- Income Planning - Income years, distributions, comfort spectrum
- Tax Planning - RMDs, tax brackets, IRMAA, QCDs
- Estate Planning - Documents status and notes
- Meeting Notes - We did, They did, Next actions

---

## Reference Materials

### evexia-dagster (Historical Reference - No Longer Used)

The initial implementation was developed in the `evexia-dagster` repository located at:
```
/Desktop/lemonade-stand/evexia-wealth/develop/evexia-dagster
```

**Important**: This repository served as a reference for understanding the Excel export requirements and field calculations. The current `tai-evexia` implementation is a complete rewrite and does NOT depend on evexia-dagster.

**Key learnings from evexia-dagster**:
- Excel sheet structure and formatting requirements
- Field calculation logic
- API integration patterns with Redtail and Orion
- Compass data model

**Status**: evexia-dagster has uncommitted changes on the `main` branch. These changes document API integration work but are not required for tai-evexia.

### Reference Test Data

Located in `~/Downloads/evexia-samples/`:

1. **Peters Family Compass** (`Peters - 2025 Wealth Coaching Journey/`)
   - Real-world compass example
   - Used for validation testing
   - Test reports: `backend/peters_compass_test_report_*.txt`

2. **Parsed Client Data** (`parsed_client_data.json`)
   - 464KB of structured client data
   - Multiple family examples
   - Field mapping reference

3. **Other Client Examples**:
   - Hanson - Investment Only Annual Review
   - Shawn and Pam Peters - 2025 Wealth Coaching Journey
   - Shulfers - 2025 Wealth Coaching Journey
   - Bodien - Income Dept. Review

### Test Validation Reports

The following reports validate the Excel export implementation:

- `backend/peters_compass_test_report_20260207_110434.txt`
  - 48 total tests (81.2% success rate)
  - 100% success on manual entry fields
  - 100% success on calculated fields
  - Validates calculation engine

---

## Prerequisites

### Required Software

1. **Docker Desktop** (latest version)
   - Download: https://www.docker.com/products/docker-desktop
   - Ensure Docker daemon is running before starting

2. **Git**
   - macOS: Pre-installed or via Homebrew
   - Verify: `git --version`

3. **Web Browser** (Chrome, Firefox, or Safari)

### Optional Tools

- **Visual Studio Code** - Recommended IDE
- **Postman** or **curl** - For API testing
- **Excel** or **LibreOffice** - For viewing exported files

---

## Initial Setup

### Step 1: Clone Repository

```bash
# If repository not yet cloned
git clone https://github.com/TeammateAI/tai-evexia.git
cd tai-evexia

# Or if already cloned, navigate to directory
cd /path/to/tai-evexia
```

### Step 2: Checkout Excel Export Branch

```bash
# Fetch latest from remote
git fetch origin

# Checkout the Excel export implementation branch
git checkout feat/excel-export-implementation

# Verify you're on the correct branch
git branch --show-current
# Should output: feat/excel-export-implementation

# Check what's included
git log --oneline -5
```

### Step 3: Verify File Structure

Ensure the following files exist:

```
tai-evexia/
├── backend/
│   ├── Dockerfile.dev              # ✅ Development Docker build
│   ├── requirements.txt            # ✅ Python dependencies
│   ├── pyproject.toml              # ✅ Poetry config (backup)
│   ├── test_excel_export.py        # ✅ Test script
│   └── src/
│       ├── main.py                 # FastAPI app
│       ├── api/v1/endpoints/
│       │   └── compass.py          # Excel export endpoint
│       └── services/
│           └── excel_export_service.py  # Excel generation
├── app/
│   └── src/app/features/compass/
│       ├── compass.api.ts          # ✅ Fixed exportExcel()
│       └── new-compass-step-4/
│           └── new-compass-step-4.ts  # ✅ Export UI
├── docker-compose.yml              # ✅ Service orchestration
├── test_excel_export_e2e.sh        # ✅ E2E test script
├── BRANCH_INFO.md                  # ✅ Pull instructions
├── EXCEL_EXPORT_FIX.md             # ✅ Implementation details
├── TEST_RESULTS.md                 # ✅ Validation results
└── COMPLETE_SETUP_GUIDE.md         # ✅ This file
```

---

## Running the Application

### Step 1: Start All Services

```bash
# Make sure you're in the tai-evexia directory
cd /path/to/tai-evexia

# Build and start all services (first time or after changes)
docker-compose up -d --build

# For subsequent runs (without rebuild):
docker-compose up -d
```

**What this does**:
- Builds backend Docker image from `backend/Dockerfile.dev`
- Starts PostgreSQL database on port 5432
- Starts backend API on port 8000
- Starts frontend dev server on port 4200

### Step 2: Wait for Services to Initialize

```bash
# Wait about 30 seconds for all services to start
sleep 30

# Check service health
docker-compose ps

# Expected output should show all services "Up"
```

### Step 3: Verify Services Are Running

```bash
# Check backend health
curl http://localhost:8000/api/v1/health

# Expected: {"status":"healthy"}

# Check frontend (browser)
open http://localhost:4200
# Should load the Angular application
```

### Service URLs

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:4200 | Angular UI |
| Backend API | http://localhost:8000 | FastAPI server |
| API Docs | http://localhost:8000/docs | Interactive API documentation |
| Database | localhost:5432 | PostgreSQL (internal) |

---

## Testing Excel Export

### Method 1: Unit Test (Mock Data)

Test the Excel generation service directly with mock data:

```bash
# Run the Python test script
docker exec evexia-backend python /app/test_excel_export.py

# Expected output:
# ✅ Excel export service test
# Created Excel file: test_compass_export.xlsx
# File size: 9964 bytes
# All 6 sheets created successfully

# Copy the generated file to local machine
docker cp evexia-backend:/app/test_compass_export.xlsx .

# Open the file (macOS)
open test_compass_export.xlsx

# Or (Linux)
xdg-open test_compass_export.xlsx
```

### Method 2: End-to-End Test (API)

Test the complete API flow:

```bash
# Make the script executable
chmod +x test_excel_export_e2e.sh

# Run the E2E test
./test_excel_export_e2e.sh

# This will:
# 1. Check backend health
# 2. List existing compass documents
# 3. Export the first compass found to Excel
# 4. Validate the file is a valid Excel document
# 5. Optionally open the file
```

### Method 3: UI Test (Manual)

Test through the frontend interface:

1. **Open the application**:
   ```
   http://localhost:4200
   ```

2. **Create or navigate to a Compass document**:
   - Create a new Compass document through the UI
   - Or navigate to an existing one

3. **Complete the Compass wizard**:
   - Fill in required fields across Steps 1-3
   - Navigate to Step 4 (Complete & Export)

4. **Click the Excel export button**:
   - The file should download immediately
   - Check your Downloads folder for:
     ```
     compass_{session_id}_YYYY-MM-DD.xlsx
     ```

5. **Open and verify the Excel file**:
   - Verify all 6 sheets are present
   - Check formatting (colors, borders, alignment)
   - Validate data matches the Compass document

### Expected Excel File Structure

When you open the exported Excel file, you should see 6 sheets:

1. **Executive Summary**
   - Client profile information
   - Portfolio summary ($223,886 total)
   - Key metrics and ratios

2. **Portfolio Details**
   - Account-by-account breakdown
   - Asset allocation percentages
   - Balance totals

3. **Income Planning**
   - Income projection years
   - Distribution analysis
   - Comfort spectrum metrics

4. **Tax Planning**
   - Required Minimum Distributions (RMDs)
   - Tax bracket analysis
   - IRMAA considerations
   - Qualified Charitable Distributions (QCDs)

5. **Estate Planning**
   - Estate documents status
   - Beneficiary information
   - Planning notes

6. **Meeting Notes**
   - What we did in the meeting
   - What client did/needs to do
   - Next action items

**Formatting Features**:
- Dark blue headers (#1F4788)
- Color-coded sections
- Professional borders
- Currency formatting ($)
- Percentage formatting (%)
- Date formatting
- Auto-fitted columns

---

## Development Workflow

### Making Code Changes

#### Backend Changes

```bash
# Backend code is in: backend/src/

# After making changes, services auto-reload (--reload flag)
# Check logs to see reload happen:
docker-compose logs -f backend

# If you add new dependencies:
# 1. Add to backend/requirements.txt
# 2. Rebuild the container:
docker-compose up -d --build backend
```

#### Frontend Changes

```bash
# Frontend code is in: app/src/

# Angular dev server auto-reloads on file changes
# Check logs:
docker-compose logs -f frontend

# If you add npm packages:
# 1. Update app/package.json
# 2. Rebuild:
docker-compose up -d --build frontend
```

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres

# Last 50 lines
docker-compose logs --tail 50 backend
```

### Database Access

```bash
# Connect to PostgreSQL
docker exec -it evexia-postgres psql -U postgres -d evexia_dev

# Common queries:
\dt                           # List tables
\d compass_snapshots          # Describe table
SELECT * FROM compass_snapshots LIMIT 5;
\q                            # Quit
```

### Stopping and Starting

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clears database)
docker-compose down -v

# Start services
docker-compose up -d

# Restart a specific service
docker-compose restart backend
```

### Clean Rebuild

If you encounter issues, try a complete rebuild:

```bash
# Stop everything and remove volumes
docker-compose down -v

# Remove all Docker build cache
docker-compose build --no-cache

# Start fresh
docker-compose up -d

# Wait and verify
sleep 30
curl http://localhost:8000/api/v1/health
```

---

## Troubleshooting

### Issue: Docker services won't start

**Symptoms**: `docker-compose up` fails or services immediately exit

**Solutions**:

```bash
# 1. Verify Docker Desktop is running
# Open Docker Desktop and check the whale icon in menu bar

# 2. Check for port conflicts
lsof -i :4200    # Frontend
lsof -i :8000    # Backend
lsof -i :5432    # Database

# Kill conflicting processes if found
kill -9 <PID>

# 3. Check Docker resources
# In Docker Desktop: Settings > Resources
# Ensure at least 4GB RAM and 2 CPUs allocated
```

### Issue: Backend fails with "Module not found"

**Symptoms**: Backend logs show `ModuleNotFoundError: No module named 'openpyxl'`

**Solution**:

```bash
# Rebuild backend with no cache
docker-compose stop backend
docker-compose build --no-cache backend
docker-compose up -d backend

# Verify dependencies installed
docker exec evexia-backend pip list | grep openpyxl
# Should show: openpyxl 3.1.x
```

### Issue: Frontend not accessible

**Symptoms**: Browser shows "connection reset" or "can't connect"

**Solution**:

```bash
# 1. Check if frontend container is running
docker-compose ps frontend

# 2. Check logs for errors
docker-compose logs frontend --tail 50

# 3. Verify the command includes --host 0.0.0.0
docker-compose exec frontend ps aux | grep npm

# 4. Restart frontend
docker-compose restart frontend
```

### Issue: Excel export returns 404

**Symptoms**: Frontend console shows "404 Not Found" when clicking export

**Solutions**:

```bash
# 1. Verify backend endpoint exists
curl http://localhost:8000/docs
# Open in browser and search for "/export/excel"

# 2. Check backend logs for errors
docker-compose logs backend --tail 100 | grep -i excel

# 3. Verify the frontend is calling correct endpoint
# Should be: GET /api/v1/compass/{session_id}/export/excel
# Check: app/src/app/features/compass/compass.api.ts line 25-27

# 4. Test endpoint directly
curl -I "http://localhost:8000/api/v1/compass/{valid-uuid}/export/excel"
# Should return: HTTP/1.1 200 OK
```

### Issue: Database connection failed

**Symptoms**: Backend logs show "password authentication failed for user postgres"

**Solution**:

```bash
# 1. Check DATABASE_URL environment variable
docker-compose exec backend env | grep DATABASE_URL

# 2. Verify postgres password in docker-compose.yml matches
# POSTGRES_PASSWORD should match password in DATABASE_URL

# 3. Reset the database
docker-compose down -v
docker-compose up -d

# 4. If issue persists, set explicit DATABASE_URL:
# In docker-compose.yml under backend.environment:
# DATABASE_URL: postgresql://postgres:postgres@postgres:5432/evexia_dev
```

### Issue: Excel file is empty or corrupted

**Symptoms**: Downloaded file is 0 bytes or won't open in Excel

**Solutions**:

```bash
# 1. Test with mock data first
docker exec evexia-backend python /app/test_excel_export.py
docker cp evexia-backend:/app/test_compass_export.xlsx .
file test_compass_export.xlsx
# Should show: Microsoft Excel 2007+

# 2. Check if openpyxl is installed
docker exec evexia-backend pip show openpyxl

# 3. Check backend logs during export
docker-compose logs backend --tail 100 | grep -i excel

# 4. Verify Compass document has data
curl http://localhost:8000/api/v1/compass/{session_id}
# Should return JSON with payload data
```

### Issue: GPG commit signing failed

**Symptoms**: Git commits fail with "gpg failed to sign the data"

**Solution**:

```bash
# Disable GPG signing for this repository
git config --local commit.gpgsign false

# Or configure GPG properly (if you want signed commits)
git config --global user.signingkey YOUR_GPG_KEY_ID
export GPG_TTY=$(tty)
```

### Getting Help

If you encounter issues not covered here:

1. **Check container logs**:
   ```bash
   docker-compose logs backend --tail 100
   docker-compose logs frontend --tail 100
   ```

2. **Verify all services are running**:
   ```bash
   docker-compose ps
   ```

3. **Check API documentation**:
   ```
   http://localhost:8000/docs
   ```

4. **Review error logs**:
   - Backend: Check Docker logs
   - Frontend: Check browser console (F12)

---

## Architecture Overview

### Technology Stack

**Backend**:
- Python 3.13
- FastAPI (web framework)
- SQLAlchemy (ORM)
- PostgreSQL (database)
- openpyxl (Excel generation)
- uvicorn (ASGI server)

**Frontend**:
- Angular (latest)
- TypeScript
- RxJS (reactive programming)
- Angular Material (UI components)

**Infrastructure**:
- Docker & Docker Compose
- Nginx (production - not in dev)

### Key Files and Their Purposes

#### Backend Structure

```
backend/
├── Dockerfile.dev              # Development Docker image
├── requirements.txt            # Python dependencies (faster than poetry)
├── pyproject.toml             # Poetry config (backup)
├── test_excel_export.py       # Unit test for Excel export
└── src/
    ├── main.py                # FastAPI app initialization
    ├── api/v1/
    │   ├── router.py          # API router aggregation
    │   └── endpoints/
    │       ├── compass.py     # Compass CRUD + Excel export
    │       └── crm.py         # CRM integration endpoints
    ├── models/
    │   └── compass.py         # SQLAlchemy models
    └── services/
        ├── excel_export_service.py      # Excel generation
        ├── computed_fields_service.py   # Field calculations
        ├── orion_service.py             # Orion API integration
        └── redtail_service.py           # Redtail API integration
```

#### Frontend Structure

```
app/src/app/features/compass/
├── compass.api.ts                    # API service (FIXED)
├── compass.service.ts                # Business logic
├── document-editor/
│   ├── document-editor.html          # Main editor UI
│   ├── document-editor.ts            # Editor component
│   └── document-editor.scss          # Styles
├── new-compass-step-1/               # Client info step
├── new-compass-step-2/               # Financial data step
├── new-compass-step-3/               # Analysis step
└── new-compass-step-4/               # Export step
    ├── new-compass-step-4.html       # Export UI
    ├── new-compass-step-4.ts         # Export logic (FIXED)
    └── new-compass-step-4.scss       # Styles
```

#### Docker Configuration

```
docker-compose.yml
├── postgres service
│   ├── Image: postgres:15
│   ├── Port: 5432
│   └── Volume: postgres_data
├── backend service
│   ├── Build: backend/Dockerfile.dev
│   ├── Port: 8000
│   ├── Depends on: postgres
│   └── Command: uvicorn with --reload
└── frontend service
    ├── Build: app/Dockerfile
    ├── Port: 4200
    └── Command: npm start with --host 0.0.0.0
```

### API Endpoints

**Compass Management**:
```
POST   /api/v1/compass                    # Create new compass
GET    /api/v1/compass?limit=N&offset=M   # List compass docs
GET    /api/v1/compass/session/:id        # Get by session ID
PATCH  /api/v1/compass/:id                # Update compass
POST   /api/v1/compass/:id/calculate      # Calculate fields
GET    /api/v1/compass/:id/export/excel   # Export to Excel ✅
```

**Team Management**:
```
GET    /api/v1/team/advisors              # List advisors
```

**Health Check**:
```
GET    /api/v1/health                     # Service health
```

### Database Schema

```sql
-- compass_snapshots table
CREATE TABLE compass_snapshots (
    report_id UUID PRIMARY KEY,           -- Unique compass ID
    client_id INTEGER,                    -- FK to client
    status VARCHAR(50),                   -- draft, published, archived
    payload JSONB,                        -- All compass data
    created_at TIMESTAMP,                 -- Creation time
    updated_at TIMESTAMP,                 -- Last update
    created_by VARCHAR(255),              -- Creator
    updated_by VARCHAR(255)               -- Last editor
);

-- Indexes
CREATE INDEX idx_compass_client ON compass_snapshots(client_id);
CREATE INDEX idx_compass_status ON compass_snapshots(status);
CREATE INDEX idx_compass_created ON compass_snapshots(created_at DESC);
```

### Data Flow: Excel Export

```
User clicks "Export Excel" button
    ↓
new-compass-step-4.ts: exportExcel()
    ↓
compass.api.ts: exportExcel(session_id)
    ↓
BaseApi: download() method
    ↓
HTTP GET /api/v1/compass/{session_id}/export/excel
    ↓
Backend: compass.py: export_compass_excel()
    ↓
Query database: CompassSnapshot.find(session_id)
    ↓
excel_export_service.py: generate_compass_excel()
    ↓
openpyxl: Create workbook with 6 sheets
    ↓
Apply formatting, colors, borders
    ↓
Return bytes: io.BytesIO(workbook)
    ↓
FastAPI: StreamingResponse (MIME type)
    ↓
Frontend receives Blob
    ↓
Create download link and trigger download
    ↓
User receives: compass_{session_id}_{date}.xlsx
```

---

## Files Used for Context (Transfer Package Contents)

This setup guide and the transfer package reference the following files:

### Documentation Files (Created)
- `COMPLETE_SETUP_GUIDE.md` - This comprehensive guide
- `BRANCH_INFO.md` - Pull instructions for remote computers
- `EXCEL_EXPORT_FIX.md` - Implementation details and fixes applied
- `TEST_RESULTS.md` - Validation test results
- `LOCAL_SETUP.md` - Quick local setup instructions

### Reference Materials (From Downloads)
- `~/Downloads/evexia-samples/parsed_client_data.json` (464KB)
- `~/Downloads/evexia-samples/Peters - 2025 Wealth Coaching Journey/`
- `~/Downloads/evexia-samples/Hanson - Investment Only Annual Review/`
- `~/Downloads/evexia-samples/Shawn and Pam Peters - 2025 Wealth Coaching Journey/`
- `~/Downloads/evexia-samples/Shulfers - 2025 Wealth Coaching Journey/`

### Test Reports (Generated)
- `backend/peters_compass_test_report_20260207_110434.txt`
- `backend/peters_compass_test_report_20260207_110200.txt`

### Modified Implementation Files
- `backend/requirements.txt` - Python dependencies
- `backend/Dockerfile.dev` - Development Docker build
- `backend/pyproject.toml` - Added openpyxl
- `backend/test_excel_export.py` - Test script
- `app/src/app/features/compass/compass.api.ts` - Fixed exportExcel()
- `app/src/app/features/compass/new-compass-step-4/new-compass-step-4.ts` - Export UI
- `docker-compose.yml` - Service orchestration

### Test Scripts
- `test_excel_export_e2e.sh` - End-to-end bash test
- `backend/test_excel_export.py` - Python unit test

---

## Next Steps After Setup

Once you have the application running successfully:

1. **Test with Reference Data**:
   - Use the Peters family data from `~/Downloads/evexia-samples/`
   - Create a Compass document with this data
   - Export and compare against expected output

2. **Integration Testing**:
   - Test Redtail API integration (if credentials available)
   - Test Orion API integration (if credentials available)
   - Verify calculated fields match expectations

3. **Create Pull Request**:
   ```bash
   # When ready to merge into dev branch
   git push origin feat/excel-export-implementation

   # Create PR via GitHub UI or CLI
   gh pr create --base dev \
     --title "feat: Excel export for Compass documents" \
     --body "Implements comprehensive 6-sheet Excel export with professional formatting"
   ```

4. **Production Deployment**:
   - Review environment variables for production
   - Update DATABASE_URL for production database
   - Configure proper authentication
   - Set up CI/CD pipeline

---

## Summary

You now have:

✅ Complete understanding of the project structure
✅ Full setup instructions for any computer
✅ Reference to evexia-dagster (historical, not required)
✅ Validation data and test reports
✅ Working Excel export implementation
✅ Troubleshooting guide for common issues
✅ Architecture overview and data flow

**Branch to pull**: `feat/excel-export-implementation`
**Repository**: https://github.com/TeammateAI/tai-evexia

For questions or issues, refer to the Troubleshooting section or review the implementation files listed above.

---

**Document Version**: 1.0
**Last Tested**: February 8, 2026
**Tested On**: macOS, Docker Desktop 4.x
**Excel Output Validated**: ✅ 6 sheets, 9.7KB, professional formatting
