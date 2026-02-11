# Compass Document Generation - Complete Implementation Guide

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture & Data Flow](#architecture--data-flow)
3. [Database Schema](#database-schema)
4. [Backend Implementation](#backend-implementation)
5. [Frontend Implementation](#frontend-implementation)
6. [Excel Export Service](#excel-export-service)
7. [Word Export Service](#word-export-service)
8. [Nested Data Structure Design](#nested-data-structure-design)
9. [API Endpoints](#api-endpoints)
10. [Testing & Validation](#testing--validation)
11. [Step-by-Step Implementation](#step-by-step-implementation)
12. [Common Issues & Solutions](#common-issues--solutions)

---

## System Overview

The Compass Document Generation system creates comprehensive financial planning documents from CRM data (Redtail) and portfolio data (Orion). The system:

- **Imports** client data from external systems (Redtail CRM, Orion portfolio management)
- **Stores** normalized data in PostgreSQL with schemas: `external_data`, `compass`, `auth`
- **Generates** structured compass reports stored as JSONB payloads
- **Exports** to Excel (6 sheets) and Word documents with nested data structures
- **Serves** data via FastAPI backend to Angular frontend

### Key Features
- UUID-based primary keys throughout
- JSONB storage for flexible nested data structures
- Nested data extraction with helper methods
- Real-time export generation (Excel/Word)
- Step-by-step wizard UI for data sync and review

---

## Architecture & Data Flow

```
┌─────────────────┐
│  External APIs  │
│  - Redtail CRM  │
│  - Orion API    │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────────────────┐
│  Data Import & Consolidation (Step Functions)       │
│  - Extract from Redtail/Orion                       │
│  - Entity resolution (match households/persons)     │
│  - Store in external_data schema                    │
└────────┬────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────┐
│  Compass Generation                                  │
│  - Build nested JSONB payload                       │
│  - Store in compass.snapshots                       │
│  - Include: household, meeting, calculations, topics│
└────────┬────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────┐
│  Export Services                                     │
│  - Excel: 6 sheets with nested data extraction     │
│  - Word: 7 sections with nested data extraction    │
└────────┬────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────┐
│  Frontend Display                                    │
│  - Angular components with step wizard              │
│  - Real-time sync status                           │
│  - Document preview and export                      │
└─────────────────────────────────────────────────────┘
```

---

## Database Schema

### Schema Organization

Three main schemas:
- **`external_data`**: Raw data from external systems (Redtail, Orion)
- **`compass`**: Compass reports and snapshots
- **`auth`**: User authentication

### Key Tables (external_data schema)

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/migrations/versions/840f604eb58b_unified_model_dbml_v2.py`

#### households
```sql
CREATE TABLE external_data.households (
    household_id UUID PRIMARY KEY,  -- UUID, not SERIAL!
    redtail_household_id VARCHAR,
    name VARCHAR NOT NULL,
    primary_phone VARCHAR,
    primary_email VARCHAR,
    address_street VARCHAR,
    address_city VARCHAR,
    address_state VARCHAR,
    address_zip VARCHAR,
    client_since DATE,
    net_worth NUMERIC(15, 2),
    marital_status VARCHAR,
    servicing_advisor VARCHAR,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/db/models/external_data/households.py`

#### persons
```sql
CREATE TABLE external_data.persons (
    person_id UUID PRIMARY KEY,
    redtail_id VARCHAR,  -- External ID from Redtail
    orion_key VARCHAR,   -- External ID from Orion
    first_name VARCHAR NOT NULL,
    last_name VARCHAR NOT NULL,
    dob DATE,
    email VARCHAR,
    phone VARCHAR,
    vulnerability_flag BOOLEAN DEFAULT false,
    tax_sensitive_udf BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**IMPORTANT**: The `persons` table does NOT have a `household_id` column! The relationship is managed through the `household_members` join table.

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/db/models/external_data/persons.py`

#### household_members (Join Table)
```sql
CREATE TABLE external_data.household_members (
    household_id UUID REFERENCES households(household_id),
    person_id UUID REFERENCES persons(person_id),
    client_index INTEGER,  -- 0 for primary, 1 for spouse
    PRIMARY KEY (household_id, person_id)
);
```

#### accounts
```sql
CREATE TABLE external_data.accounts (
    account_id UUID PRIMARY KEY,
    household_id UUID REFERENCES households(household_id) NOT NULL,
    owner_id UUID REFERENCES persons(person_id) NOT NULL,  -- UUID FK!
    external_account_id VARCHAR,  -- Redtail/Orion ID
    name VARCHAR NOT NULL,
    account_type VARCHAR,
    balance NUMERIC(15, 2) NOT NULL,
    is_qualified BOOLEAN,
    cumulative_distributions NUMERIC(15, 2) DEFAULT 0,
    beneficiaries_text TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/db/models/external_data/accounts.py`

#### meetings
```sql
CREATE TABLE external_data.meetings (
    meeting_id UUID PRIMARY KEY,
    household_id UUID REFERENCES households(household_id) NOT NULL,
    external_event_id VARCHAR,  -- Redtail activity ID
    meeting_date DATE NOT NULL,
    meeting_type VARCHAR NOT NULL,
    team_notes TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Compass Schema Tables

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/migrations/versions/5088a3720060_core_compass_data_model.py`

#### compass.snapshots
```sql
CREATE TABLE compass.snapshots (
    report_id UUID PRIMARY KEY,  -- Single report per meeting
    meeting_id UUID REFERENCES external_data.meetings(meeting_id) NOT NULL,
    trigger_type VARCHAR NOT NULL,  -- 'manual', 'scheduled', 'automatic'
    status VARCHAR NOT NULL,  -- 'draft', 'finalized', 'archived'
    created_by UUID REFERENCES auth.users(user_id),
    last_edited_by UUID REFERENCES auth.users(user_id),
    finalized_by UUID REFERENCES auth.users(user_id),
    finalized_at TIMESTAMP,
    pdf_url VARCHAR,
    payload JSONB NOT NULL,  -- The complete compass data
    generated_at TIMESTAMP DEFAULT NOW(),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/db/models/compass/snapshots.py`

---

## Backend Implementation

### SQLAlchemy Models

**Key Pattern**: All models use UUID primary keys and declarative base with schemas.

```python
from sqlalchemy import Column, String, DateTime, UUID
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from src.db.base import Base

class Household(Base):
    __tablename__ = "households"
    __table_args__ = {"schema": "external_data"}

    household_id = Column(PG_UUID(as_uuid=True), primary_key=True)
    name = Column(String, nullable=False)
    # ... other columns
```

### Data Import Services

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/services/redtail_service.py`

The RedtailService handles API integration:

```python
class RedtailService:
    async def get_household(self, household_id: str) -> Dict[str, Any]:
        """Fetch household from Redtail API"""
        # GET /contacts/{id}

    async def get_accounts(self, household_id: str) -> List[Dict[str, Any]]:
        """Fetch accounts for household"""
        # GET /contacts/{id}/accounts
```

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/services/orion_service.py`

The OrionService handles portfolio data:

```python
class OrionService:
    async def get_portfolio(self, client_id: str) -> Dict[str, Any]:
        """Fetch portfolio data from Orion API"""
        # Uses Orion REST API v2
```

### Entity Resolution

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/services/entity_resolver.py`

Critical service that matches records across systems:

```python
class EntityResolver:
    async def resolve_household(
        self,
        redtail_data: Dict,
        orion_data: Dict
    ) -> UUID:
        """
        Match household across systems using:
        - Name similarity
        - Contact info
        - External IDs

        Returns existing household_id or creates new one
        """
```

### Compass Generation

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/services/compass.py`

The CompassService builds the nested JSONB payload:

```python
class CompassService:
    async def generate_compass(
        self,
        meeting_id: UUID
    ) -> Dict[str, Any]:
        """
        Generate complete compass payload from meeting data

        Returns nested structure:
        {
            "household": {
                "name": str,
                "clients": [
                    {
                        "firstName": str,
                        "lastName": str,
                        "age": int,
                        "email": str,
                        "employment": str
                    }
                ],
                "contactInfo": {...},
                "accounts": [
                    {
                        "name": str,
                        "accountType": str,
                        "balance": float,
                        "isQualified": bool,
                        "owner": str,
                        "custodian": str,
                        "beneficiariesText": str
                    }
                ],
                "estatePlan": {...},
                "professionalTeam": {...}
            },
            "meeting": {
                "id": str,
                "date": str,
                "type": str,
                "attendees": [...],
                "agenda": [...]
            },
            "calculations": {
                "incomeYears": {...},
                "rmd": {...},
                "taxPlanning": {...}
            },
            "topics": [...],
            "we_did": [...],
            "they_did": [...],
            "next_meeting_actions": [...]
        }
        """

        # 1. Fetch meeting
        meeting = await self.get_meeting(meeting_id)

        # 2. Fetch household and members
        household = await self.get_household(meeting.household_id)
        members = await self.get_household_members(household.household_id)

        # 3. Fetch accounts
        accounts = await self.get_accounts(household.household_id)

        # 4. Build nested payload
        payload = {
            "household": self._build_household_data(household, members, accounts),
            "meeting": self._build_meeting_data(meeting),
            "calculations": self._calculate_metrics(accounts),
            "topics": []  # Populated by AI or manual entry
        }

        # 5. Save to compass.snapshots
        snapshot = await self.save_snapshot(meeting_id, payload)
        return snapshot
```

### Step Functions for Data Pipeline

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/step-functions/functions/extract_redtail/handler.py`

Extract phase:
```python
async def extract_redtail(event: Dict) -> Dict:
    """
    Extract data from Redtail API
    Input: {"household_id": "123", "meeting_id": "uuid"}
    Output: {"redtail_data": {...}, "status": "success"}
    """
```

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/step-functions/functions/consolidate_data/handler.py`

Consolidate phase:
```python
async def consolidate_data(event: Dict) -> Dict:
    """
    Merge Redtail + Orion data, resolve entities, store in DB
    Input: {
        "redtail_data": {...},
        "orion_data": {...},
        "meeting_id": "uuid"
    }
    Output: {
        "household_id": "uuid",
        "status": "success"
    }
    """
```

---

## Frontend Implementation

### Angular Component Structure

**Base Path**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/frontend/src/app/features/compass/`

### Step 2: Data Sync Component

**File Reference**: `new-compass-step-2/new-compass-step-2.ts`

```typescript
export class NewCompassStep2 {
    syncStatus: {
        redtail: 'pending' | 'syncing' | 'complete' | 'error';
        orion: 'pending' | 'syncing' | 'complete' | 'error';
    } = {
        redtail: 'pending',
        orion: 'pending'
    };

    async syncData(source: 'redtail' | 'orion'): Promise<void> {
        this.syncStatus[source] = 'syncing';

        try {
            // Trigger step function execution
            await this.compassApi.triggerSync(this.compassId, source);

            // Poll for completion
            const result = await this.pollSyncStatus(this.compassId, source);

            this.syncStatus[source] = 'complete';
        } catch (error) {
            this.syncStatus[source] = 'error';
            console.error(`Sync error for ${source}:`, error);
        }
    }

    private async pollSyncStatus(
        compassId: string,
        source: string
    ): Promise<any> {
        return new Promise((resolve, reject) => {
            const interval = setInterval(async () => {
                const status = await this.compassApi.getSyncStatus(compassId, source);

                if (status === 'complete') {
                    clearInterval(interval);
                    resolve(status);
                } else if (status === 'error') {
                    clearInterval(interval);
                    reject(new Error('Sync failed'));
                }
            }, 2000); // Poll every 2 seconds
        });
    }
}
```

**File Reference**: `new-compass-step-2/new-compass-step-2.html`

```html
<div class="sync-card">
    <h3>Redtail CRM</h3>
    <div class="status-indicator" [ngClass]="syncStatus.redtail">
        <span *ngIf="syncStatus.redtail === 'pending'">Ready to sync</span>
        <span *ngIf="syncStatus.redtail === 'syncing'">
            <i class="spinner"></i> Syncing...
        </span>
        <span *ngIf="syncStatus.redtail === 'complete'">
            <i class="check"></i> Complete
        </span>
    </div>
    <button (click)="syncData('redtail')"
            [disabled]="syncStatus.redtail === 'syncing'">
        Sync Redtail
    </button>
</div>
```

### Step 4: Export Component

**File Reference**: `new-compass-step-4/new-compass-step-4.ts`

**CRITICAL FIX**: Use RxJS `finalize()` operator to prevent stuck loading screens:

```typescript
import { finalize } from 'rxjs/operators';

export class NewCompassStep4 {
    loading = false;

    exportExcel(): void {
        this.loading = true;

        this.compassApi.exportExcel(this.compassId)
            .pipe(finalize(() => this.loading = false))  // Always runs!
            .subscribe({
                next: (response: any) => {
                    // Create blob and download
                    const blob = new Blob([response], {
                        type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                    });

                    const url = window.URL.createObjectURL(blob);
                    const link = document.createElement('a');
                    link.href = url;
                    link.download = `compass-${this.compassId}.xlsx`;
                    link.click();
                    window.URL.revokeObjectURL(url);
                },
                error: (error) => {
                    console.error('Error exporting Excel:', error);
                    // loading = false is handled by finalize()
                }
            });
    }

    exportWord(): void {
        this.loading = true;

        this.compassApi.exportWord(this.compassId)
            .pipe(finalize(() => this.loading = false))
            .subscribe({
                next: (response: any) => {
                    const blob = new Blob([response], {
                        type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
                    });

                    const url = window.URL.createObjectURL(blob);
                    const link = document.createElement('a');
                    link.href = url;
                    link.download = `compass-${this.compassId}.docx`;
                    link.click();
                    window.URL.revokeObjectURL(url);
                },
                error: (error) => {
                    console.error('Error exporting Word:', error);
                }
            });
    }
}
```

### Compass API Service

**File Reference**: `compass.api.ts`

```typescript
export class CompassApiService {
    exportExcel(compassId: string): Observable<ArrayBuffer> {
        return this.http.get(
            `${this.apiUrl}/compass/${compassId}/export/excel`,
            {
                responseType: 'arraybuffer',
                headers: new HttpHeaders({
                    'Accept': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                })
            }
        );
    }

    exportWord(compassId: string): Observable<ArrayBuffer> {
        return this.http.get(
            `${this.apiUrl}/compass/${compassId}/export/word`,
            {
                responseType: 'arraybuffer',
                headers: new HttpHeaders({
                    'Accept': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
                })
            }
        );
    }
}
```

---

## Excel Export Service

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/services/excel_export_service.py`

### Architecture

The Excel export creates **6 sheets** from a nested JSONB payload:

1. **Client Information** - Basic household/client data
2. **Accounts** - All accounts with balances
3. **Meeting Details** - Meeting metadata
4. **Calculations** - Income years, RMD, tax planning
5. **Discussion Topics** - Agenda items and notes
6. **Action Items** - We did, they did, next actions

### Key Design Pattern: Helper Methods for Nested Data

```python
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from typing import Dict, Any, List

class ExcelExportService:
    def __init__(self):
        self.header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        self.header_font = Font(color="FFFFFF", bold=True)
        self.bold_font = Font(bold=True)

    def _get_client(self, data: Dict[str, Any], index: int = 0) -> Dict[str, Any]:
        """
        Extract client data from nested structure

        Args:
            data: Complete JSONB payload
            index: Client index (0 = primary, 1 = spouse)

        Returns:
            Client dict or empty dict if not found
        """
        try:
            return data.get('household', {}).get('clients', [])[index] or {}
        except (IndexError, KeyError):
            return {}

    def _get_household(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract household data"""
        return data.get('household', {})

    def _get_meeting(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract meeting data"""
        return data.get('meeting', {})

    def _get_calculations(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract calculations data"""
        return data.get('calculations', {})

    async def generate_excel(self, snapshot_data: Dict[str, Any]) -> BytesIO:
        """
        Generate Excel workbook from compass snapshot

        Args:
            snapshot_data: Complete JSONB payload from compass.snapshots

        Returns:
            BytesIO buffer containing Excel file
        """
        wb = Workbook()
        wb.remove(wb.active)  # Remove default sheet

        # Generate all sheets
        self._create_client_info_sheet(wb, snapshot_data)
        self._create_accounts_sheet(wb, snapshot_data)
        self._create_meeting_sheet(wb, snapshot_data)
        self._create_calculations_sheet(wb, snapshot_data)
        self._create_topics_sheet(wb, snapshot_data)
        self._create_actions_sheet(wb, snapshot_data)

        # Save to buffer
        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer
```

### Sheet 1: Client Information

```python
def _create_client_info_sheet(self, wb: Workbook, data: Dict[str, Any]):
    """Create Client Information sheet"""
    ws = wb.create_sheet("Client Information")

    # Extract data using helper methods
    household = self._get_household(data)
    client1 = self._get_client(data, 0)
    client2 = self._get_client(data, 1)
    contact_info = household.get('contactInfo', {})

    # Header
    ws.merge_cells('A1:D1')
    ws['A1'] = 'CLIENT INFORMATION'
    ws['A1'].font = self.header_font
    ws['A1'].fill = self.header_fill
    ws['A1'].alignment = Alignment(horizontal='center')

    # Household name
    row = 3
    ws[f'A{row}'] = 'Household Name:'
    ws[f'A{row}'].font = self.bold_font
    ws[f'B{row}'] = household.get('name', 'N/A')

    # Client 1
    row += 2
    ws[f'A{row}'] = 'Primary Client:'
    ws[f'A{row}'].font = self.bold_font
    row += 1
    ws[f'A{row}'] = 'Name:'
    ws[f'B{row}'] = f"{client1.get('firstName', '')} {client1.get('lastName', '')}"
    row += 1
    ws[f'A{row}'] = 'Age:'
    ws[f'B{row}'] = client1.get('age', 'N/A')
    row += 1
    ws[f'A{row}'] = 'Email:'
    ws[f'B{row}'] = client1.get('email', 'N/A')

    # Client 2 (if exists)
    if client2:
        row += 2
        ws[f'A{row}'] = 'Spouse/Partner:'
        ws[f'A{row}'].font = self.bold_font
        row += 1
        ws[f'A{row}'] = 'Name:'
        ws[f'B{row}'] = f"{client2.get('firstName', '')} {client2.get('lastName', '')}"
        # ... similar pattern

    # Contact info
    row += 2
    ws[f'A{row}'] = 'Contact Information:'
    ws[f'A{row}'].font = self.bold_font
    row += 1
    ws[f'A{row}'] = 'Phone:'
    ws[f'B{row}'] = contact_info.get('phone', 'N/A')
    row += 1
    ws[f'A{row}'] = 'Email:'
    ws[f'B{row}'] = contact_info.get('email', 'N/A')
    row += 1
    ws[f'A{row}'] = 'Address:'
    ws[f'B{row}'] = contact_info.get('address', 'N/A')

    # Auto-width columns
    ws.column_dimensions['A'].width = 20
    ws.column_dimensions['B'].width = 40
```

### Sheet 2: Accounts

```python
def _create_accounts_sheet(self, wb: Workbook, data: Dict[str, Any]):
    """Create Accounts sheet"""
    ws = wb.create_sheet("Accounts")

    # Extract accounts from nested structure
    household = self._get_household(data)
    accounts = household.get('accounts', [])

    # Header row
    headers = ['Account Name', 'Type', 'Owner', 'Custodian', 'Balance', 'Qualified', 'Beneficiaries']
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = self.header_font
        cell.fill = self.header_fill
        cell.alignment = Alignment(horizontal='center')

    # Data rows
    for row_idx, account in enumerate(accounts, start=2):
        ws.cell(row=row_idx, column=1, value=account.get('name', ''))
        ws.cell(row=row_idx, column=2, value=account.get('accountType', ''))
        ws.cell(row=row_idx, column=3, value=account.get('owner', ''))
        ws.cell(row=row_idx, column=4, value=account.get('custodian', ''))
        ws.cell(row=row_idx, column=5, value=account.get('balance', 0))
        ws.cell(row=row_idx, column=6, value='Yes' if account.get('isQualified') else 'No')
        ws.cell(row=row_idx, column=7, value=account.get('beneficiariesText', ''))

    # Total row
    total_row = len(accounts) + 2
    ws.cell(row=total_row, column=4, value='Total:').font = self.bold_font
    ws.cell(row=total_row, column=5, value=sum(a.get('balance', 0) for a in accounts))

    # Format balance column as currency
    for row in range(2, total_row + 1):
        ws.cell(row=row, column=5).number_format = '$#,##0.00'

    # Auto-width
    ws.column_dimensions['A'].width = 35
    ws.column_dimensions['B'].width = 20
    ws.column_dimensions['C'].width = 25
    ws.column_dimensions['D'].width = 15
    ws.column_dimensions['E'].width = 15
    ws.column_dimensions['F'].width = 10
    ws.column_dimensions['G'].width = 30
```

### Sheet 4: Calculations

```python
def _create_calculations_sheet(self, wb: Workbook, data: Dict[str, Any]):
    """Create Calculations sheet with nested data"""
    ws = wb.create_sheet("Calculations")

    # Extract calculations
    calculations = self._get_calculations(data)
    income_years = calculations.get('incomeYears', {})
    rmd = calculations.get('rmd', {})
    tax_planning = calculations.get('taxPlanning', {})

    # Income Years section
    row = 1
    ws[f'A{row}'] = 'INCOME YEARS CALCULATION'
    ws[f'A{row}'].font = self.header_font
    ws[f'A{row}'].fill = self.header_fill

    row += 2
    ws[f'A{row}'] = 'Total Income Accounts:'
    ws[f'B{row}'] = income_years.get('totalIncomeAccounts', 0)
    ws[f'B{row}'].number_format = '$#,##0.00'

    row += 1
    ws[f'A{row}'] = 'Annual Withdrawals:'
    ws[f'B{row}'] = income_years.get('annualWithdrawals', 0)
    ws[f'B{row}'].number_format = '$#,##0.00'

    row += 1
    ws[f'A{row}'] = 'Income Years:'
    ws[f'B{row}'] = income_years.get('incomeYears', 0)
    ws[f'B{row}'].number_format = '0.0'

    row += 1
    ws[f'A{row}'] = 'Target Range:'
    ws[f'B{row}'] = income_years.get('targetRange', 'N/A')

    row += 1
    ws[f'A{row}'] = 'Status:'
    ws[f'B{row}'] = income_years.get('status', 'N/A')

    # RMD section
    if rmd:
        row += 3
        ws[f'A{row}'] = 'REQUIRED MINIMUM DISTRIBUTIONS'
        ws[f'A{row}'].font = self.header_font
        ws[f'A{row}'].fill = self.header_fill

        # ... similar pattern for RMD data

    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['B'].width = 20
```

---

## Word Export Service

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/services/word_export_service.py`

### Architecture

The Word export creates **7 sections**:

1. Title Page
2. Executive Summary
3. Client Profile
4. Portfolio Summary
5. Income Planning
6. Tax Planning & Estate Planning
7. Meeting Notes

### Implementation

```python
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from io import BytesIO
from typing import Dict, Any

class WordExportService:
    def __init__(self):
        self.primary_color = RGBColor(54, 96, 146)  # Brand blue
        self.secondary_color = RGBColor(100, 100, 100)

    # Same helper methods as Excel service
    def _get_client(self, data: Dict[str, Any], index: int = 0) -> Dict[str, Any]:
        try:
            return data.get('household', {}).get('clients', [])[index] or {}
        except (IndexError, KeyError):
            return {}

    def _get_household(self, data: Dict[str, Any]) -> Dict[str, Any]:
        return data.get('household', {})

    def _get_meeting(self, data: Dict[str, Any]) -> Dict[str, Any]:
        return data.get('meeting', {})

    def _get_calculations(self, data: Dict[str, Any]) -> Dict[str, Any]:
        return data.get('calculations', {})

    async def generate_word(self, snapshot_data: Dict[str, Any]) -> BytesIO:
        """Generate Word document from compass snapshot"""
        doc = Document()

        # Set default font
        style = doc.styles['Normal']
        font = style.font
        font.name = 'Calibri'
        font.size = Pt(11)

        # Generate sections
        self._create_title_page(doc, snapshot_data)
        doc.add_page_break()

        self._create_executive_summary(doc, snapshot_data)
        doc.add_page_break()

        self._create_client_profile(doc, snapshot_data)
        self._create_portfolio_summary(doc, snapshot_data)
        self._create_income_planning(doc, snapshot_data)
        self._create_tax_estate_planning(doc, snapshot_data)
        self._create_meeting_notes(doc, snapshot_data)

        # Save to buffer
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer

    def _create_title_page(self, doc: Document, data: Dict[str, Any]):
        """Create title page"""
        household = self._get_household(data)
        meeting = self._get_meeting(data)

        # Title
        title = doc.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = title.add_run('COMPASS FINANCIAL PLAN')
        run.font.size = Pt(28)
        run.font.color.rgb = self.primary_color
        run.bold = True

        # Household name
        doc.add_paragraph()  # Spacing
        name = doc.add_paragraph()
        name.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = name.add_run(household.get('name', 'N/A'))
        run.font.size = Pt(20)
        run.bold = True

        # Meeting date
        doc.add_paragraph()
        date_para = doc.add_paragraph()
        date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = date_para.add_run(f"Meeting Date: {meeting.get('date', 'N/A')}")
        run.font.size = Pt(14)
        run.font.color.rgb = self.secondary_color

    def _create_portfolio_summary(self, doc: Document, data: Dict[str, Any]):
        """Create portfolio summary section"""
        household = self._get_household(data)
        accounts = household.get('accounts', [])

        # Section header
        heading = doc.add_heading('Portfolio Summary', level=1)
        heading.runs[0].font.color.rgb = self.primary_color

        # Create table
        table = doc.add_table(rows=1, cols=5)
        table.style = 'Light Grid Accent 1'

        # Header row
        header_cells = table.rows[0].cells
        headers = ['Account Name', 'Type', 'Owner', 'Balance', 'Qualified']
        for i, header_text in enumerate(headers):
            cell = header_cells[i]
            cell.text = header_text
            run = cell.paragraphs[0].runs[0]
            run.font.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Data rows
        for account in accounts:
            row_cells = table.add_row().cells
            row_cells[0].text = account.get('name', '')
            row_cells[1].text = account.get('accountType', '')
            row_cells[2].text = account.get('owner', '')
            row_cells[3].text = f"${account.get('balance', 0):,.2f}"
            row_cells[4].text = 'Yes' if account.get('isQualified') else 'No'

        # Total row
        total_balance = sum(a.get('balance', 0) for a in accounts)
        row_cells = table.add_row().cells
        row_cells[2].text = 'Total Portfolio:'
        run = row_cells[2].paragraphs[0].runs[0]
        run.font.bold = True
        row_cells[3].text = f"${total_balance:,.2f}"
        run = row_cells[3].paragraphs[0].runs[0]
        run.font.bold = True

        doc.add_paragraph()  # Spacing

    def _create_income_planning(self, doc: Document, data: Dict[str, Any]):
        """Create income planning section with calculations"""
        calculations = self._get_calculations(data)
        income_years = calculations.get('incomeYears', {})

        # Section header
        heading = doc.add_heading('Income Planning', level=1)
        heading.runs[0].font.color.rgb = self.primary_color

        # Income years analysis
        doc.add_heading('Income Department Analysis', level=2)

        p = doc.add_paragraph()
        p.add_run('Total Income Accounts: ').bold = True
        p.add_run(f"${income_years.get('totalIncomeAccounts', 0):,.2f}")

        p = doc.add_paragraph()
        p.add_run('Annual Withdrawals: ').bold = True
        p.add_run(f"${income_years.get('annualWithdrawals', 0):,.2f}")

        p = doc.add_paragraph()
        p.add_run('Current Income Years: ').bold = True
        p.add_run(f"{income_years.get('incomeYears', 0):.1f} years")

        p = doc.add_paragraph()
        p.add_run('Target Range: ').bold = True
        p.add_run(income_years.get('targetRange', 'N/A'))

        p = doc.add_paragraph()
        p.add_run('Status: ').bold = True
        status_run = p.add_run(income_years.get('status', 'N/A'))
        # Color code the status
        if 'within target' in income_years.get('status', '').lower():
            status_run.font.color.rgb = RGBColor(0, 128, 0)  # Green
        elif 'below' in income_years.get('status', '').lower():
            status_run.font.color.rgb = RGBColor(255, 0, 0)  # Red

        doc.add_paragraph()
```

---

## Nested Data Structure Design

### Core Philosophy

The JSONB payload in `compass.snapshots.payload` is the **single source of truth** for all exports. This design:

1. **Decouples** data structure from database schema
2. **Enables** flexible evolution without migrations
3. **Supports** AI-generated content (topics, summaries)
4. **Facilitates** versioning and audit trails

### Standard Structure

```json
{
    "household": {
        "name": "Client Name",
        "clients": [
            {
                "firstName": "John",
                "lastName": "Doe",
                "age": 65,
                "email": "john@example.com",
                "employment": "Retired"
            },
            {
                "firstName": "Jane",
                "lastName": "Doe",
                "age": 63,
                "email": "jane@example.com",
                "employment": "Part-time"
            }
        ],
        "contactInfo": {
            "phone": "555-1234",
            "address": "123 Main St, City, ST 12345",
            "email": "primary@example.com",
            "clientSince": "2020-01-15"
        },
        "accounts": [
            {
                "name": "John's IRA",
                "accountType": "Traditional IRA",
                "balance": 500000.00,
                "isQualified": true,
                "owner": "John Doe",
                "custodian": "Schwab",
                "beneficiariesText": "Jane Doe - 100%",
                "distributions": {
                    "ytd": 25000.00,
                    "monthly": 2083.33
                },
                "rmd": {
                    "required": 18000.00,
                    "satisfied": true
                }
            }
        ],
        "estatePlan": {
            "powerOfAttorney": {
                "hasFinancialPOA": true,
                "financialPOAName": "Adult Child",
                "hasHealthcarePOA": true,
                "healthcarePOAName": "Adult Child",
                "status": "active"
            },
            "trustedContacts": [
                {
                    "name": "Contact Name",
                    "relationship": "daughter",
                    "phone": "555-5678",
                    "email": "daughter@example.com"
                }
            ],
            "beneficiariesText": "Children equally",
            "doneThoughEvexia": true,
            "copyOnFile": true,
            "lastReview": "2024-06-15"
        },
        "professionalTeam": {
            "cpaName": "CPA Firm",
            "cpaPhone": "555-1111",
            "cpaEmail": "cpa@firm.com",
            "attorneyName": "Law Firm",
            "attorneyPhone": "555-2222",
            "attorneyEmail": "attorney@firm.com"
        }
    },
    "meeting": {
        "id": "uuid-string",
        "date": "2024-12-15",
        "type": "Annual Review",
        "series": "Focus Meeting 2",
        "attendees": ["Advisor 1", "Advisor 2"],
        "preparedBy": ["Advisor", "Paraplanner"],
        "agenda": [
            "Topic 1: Income Review",
            "Topic 2: Tax Planning",
            "Topic 3: Estate Update"
        ],
        "milestones": {
            "clientAnniversary": "2020-01-15",
            "yearsAsClient": 4,
            "founderProBono": false,
            "comfortSpectrum": "4-5 years",
            "currentStatus": "Within target"
        }
    },
    "calculations": {
        "incomeYears": {
            "totalIncomeAccounts": 800000.00,
            "monthlyDistributions": 6666.67,
            "annualWithdrawals": 80000.00,
            "incomeYears": 10.0,
            "targetRange": "4-5 years",
            "status": "Above target"
        },
        "rmd": {
            "totalRequired": 35000.00,
            "totalSatisfied": 35000.00,
            "status": "Satisfied",
            "accounts": [
                {
                    "accountName": "John's IRA",
                    "required": 18000.00,
                    "satisfied": 18000.00
                }
            ]
        },
        "taxPlanning": {
            "effectiveTaxRate": 15.5,
            "marginalBracket": "22%",
            "withholdingRate": 20.0,
            "estimatedTaxDue": 5000.00
        }
    },
    "topics": [
        {
            "id": "topic-1",
            "title": "Income Department Review",
            "content": "Detailed discussion content...",
            "category": "income"
        },
        {
            "id": "topic-2",
            "title": "Tax Planning for 2025",
            "content": "Tax strategies discussed...",
            "category": "tax"
        }
    ],
    "we_did": [
        {"description": "Reviewed portfolio performance"},
        {"description": "Analyzed tax efficiency"}
    ],
    "they_did": [
        {"description": "Confirmed risk tolerance"},
        {"description": "Provided updated estate documents"}
    ],
    "next_meeting_actions": [
        {"action": "Rebalance portfolio to target allocation"},
        {"action": "Schedule CPA meeting for tax review"}
    ],
    "notes": "Overall excellent meeting. Clients are pleased with progress."
}
```

### Helper Method Pattern

**Every export service** should use these standard helper methods:

```python
class BaseExportService:
    """Base class for all export services"""

    def _get_client(self, data: Dict[str, Any], index: int = 0) -> Dict[str, Any]:
        """Get client by index (0=primary, 1=spouse)"""
        try:
            return data.get('household', {}).get('clients', [])[index] or {}
        except (IndexError, KeyError):
            return {}

    def _get_household(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Get household section"""
        return data.get('household', {})

    def _get_meeting(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Get meeting section"""
        return data.get('meeting', {})

    def _get_calculations(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Get calculations section"""
        return data.get('calculations', {})

    def _get_accounts(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get all accounts"""
        return self._get_household(data).get('accounts', [])

    def _get_topics(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get all topics"""
        return data.get('topics', [])
```

**Why this pattern?**

1. **Null safety**: Returns empty dict/list instead of throwing errors
2. **Consistency**: Same navigation pattern across all services
3. **Maintainability**: Change structure in one place
4. **Testability**: Easy to mock data for testing

---

## API Endpoints

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/api/v1/router.py`

### Compass Endpoints

```python
from fastapi import APIRouter, HTTPException, Response
from src.services.compass import CompassService
from src.services.excel_export_service import ExcelExportService
from src.services.word_export_service import WordExportService

router = APIRouter(prefix="/api/v1")

@router.post("/compass/generate")
async def generate_compass(
    meeting_id: str,
    compass_service: CompassService = Depends()
):
    """
    Generate compass report from meeting

    POST /api/v1/compass/generate
    Body: {"meeting_id": "uuid"}
    Response: {
        "report_id": "uuid",
        "status": "draft",
        "payload": {...}
    }
    """
    try:
        result = await compass_service.generate_compass(meeting_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/compass/{report_id}")
async def get_compass(
    report_id: str,
    compass_service: CompassService = Depends()
):
    """
    Get compass report by ID

    GET /api/v1/compass/{report_id}
    Response: {
        "report_id": "uuid",
        "meeting_id": "uuid",
        "status": "draft",
        "payload": {...},
        "created_at": "timestamp"
    }
    """
    snapshot = await compass_service.get_snapshot(report_id)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Compass not found")
    return snapshot

@router.get("/compass/{report_id}/export/excel")
async def export_excel(
    report_id: str,
    compass_service: CompassService = Depends(),
    excel_service: ExcelExportService = Depends()
):
    """
    Export compass to Excel

    GET /api/v1/compass/{report_id}/export/excel
    Response: Binary Excel file
    Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
    """
    # Get snapshot data
    snapshot = await compass_service.get_snapshot(report_id)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Compass not found")

    # Generate Excel
    excel_buffer = await excel_service.generate_excel(snapshot.payload)

    # Return as downloadable file
    return Response(
        content=excel_buffer.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename=compass-{report_id}.xlsx"
        }
    )

@router.get("/compass/{report_id}/export/word")
async def export_word(
    report_id: str,
    compass_service: CompassService = Depends(),
    word_service: WordExportService = Depends()
):
    """
    Export compass to Word

    GET /api/v1/compass/{report_id}/export/word
    Response: Binary Word file
    Content-Type: application/vnd.openxmlformats-officedocument.wordprocessingml.document
    """
    snapshot = await compass_service.get_snapshot(report_id)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Compass not found")

    word_buffer = await word_service.generate_word(snapshot.payload)

    return Response(
        content=word_buffer.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={
            "Content-Disposition": f"attachment; filename=compass-{report_id}.docx"
        }
    )

@router.post("/compass/{report_id}/sync")
async def trigger_sync(
    report_id: str,
    source: str,  # 'redtail' or 'orion'
    step_function_service: StepFunctionService = Depends()
):
    """
    Trigger data sync from external source

    POST /api/v1/compass/{report_id}/sync
    Body: {"source": "redtail"}
    Response: {
        "execution_arn": "arn:aws:states:...",
        "status": "RUNNING"
    }
    """
    execution = await step_function_service.start_execution(
        report_id=report_id,
        source=source
    )
    return execution

@router.get("/compass/{report_id}/sync/status")
async def get_sync_status(
    report_id: str,
    source: str,
    step_function_service: StepFunctionService = Depends()
):
    """
    Get sync status

    GET /api/v1/compass/{report_id}/sync/status?source=redtail
    Response: {
        "status": "SUCCEEDED|RUNNING|FAILED",
        "output": {...}
    }
    """
    status = await step_function_service.get_execution_status(report_id, source)
    return status
```

### Step Function Execution Service

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/api/v1/compass_stepfunctions.py`

```python
import boto3
import json
from typing import Dict, Any

class StepFunctionService:
    def __init__(self):
        self.client = boto3.client('stepfunctions')
        self.state_machine_arn = os.getenv('COMPASS_STATE_MACHINE_ARN')

    async def start_execution(
        self,
        report_id: str,
        source: str
    ) -> Dict[str, Any]:
        """Start step function execution"""

        input_data = {
            "report_id": report_id,
            "source": source,
            "timestamp": datetime.utcnow().isoformat()
        }

        response = self.client.start_execution(
            stateMachineArn=self.state_machine_arn,
            name=f"{report_id}-{source}-{int(time.time())}",
            input=json.dumps(input_data)
        )

        return {
            "execution_arn": response['executionArn'],
            "status": "RUNNING",
            "start_date": response['startDate'].isoformat()
        }

    async def get_execution_status(
        self,
        report_id: str,
        source: str
    ) -> Dict[str, Any]:
        """Get execution status by report_id and source"""

        # Find latest execution for this report/source
        executions = self.client.list_executions(
            stateMachineArn=self.state_machine_arn,
            maxResults=10
        )

        # Filter by name pattern
        target_name = f"{report_id}-{source}"
        matching = [
            e for e in executions['executions']
            if target_name in e['name']
        ]

        if not matching:
            return {"status": "NOT_FOUND"}

        latest = matching[0]

        # Get detailed status
        details = self.client.describe_execution(
            executionArn=latest['executionArn']
        )

        result = {
            "status": details['status'],  # RUNNING, SUCCEEDED, FAILED
            "start_date": details['startDate'].isoformat(),
        }

        if details['status'] == 'SUCCEEDED':
            result['output'] = json.loads(details.get('output', '{}'))
        elif details['status'] == 'FAILED':
            result['error'] = details.get('error', 'Unknown error')

        return result
```

---

## Testing & Validation

### Local Testing with Bodien Data

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/bodien_data_cloud.sql`

**Complete test dataset** with Ron & Linda Bodien:
- Household with UUID primary key
- 3 persons (Ron, Linda, Patrick)
- 5 accounts (IRAs, brokerage, checking, savings)
- Complete compass snapshot with nested JSONB

**To test locally:**

1. Load test data:
```bash
cd backend
psql -d evexia -f bodien_data_cloud.sql
```

2. Verify data:
```sql
-- Check household
SELECT * FROM external_data.households
WHERE household_id = '18415000-0000-0000-0000-000000000000';

-- Check compass snapshot
SELECT report_id, meeting_id, status,
       jsonb_pretty(payload)
FROM compass.snapshots
WHERE report_id = '423b7952-f0d8-45ea-8514-e5c0e192cd68';
```

3. Test exports:
```bash
# Start backend
uvicorn src.main:app --reload

# Test Excel export
curl -o test.xlsx http://localhost:8080/api/v1/compass/423b7952-f0d8-45ea-8514-e5c0e192cd68/export/excel

# Test Word export
curl -o test.docx http://localhost:8080/api/v1/compass/423b7952-f0d8-45ea-8514-e5c0e192cd68/export/word
```

### Validation Scripts

**File Reference**: `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/test_compass_data_flow.sh`

```bash
#!/bin/bash
# Test complete compass data flow

REPORT_ID="423b7952-f0d8-45ea-8514-e5c0e192cd68"
API_URL="http://localhost:8080/api/v1"

echo "Testing Compass Data Flow..."

# 1. Get compass snapshot
echo "1. Fetching compass snapshot..."
curl -s "${API_URL}/compass/${REPORT_ID}" | jq '.payload.household.name'

# 2. Export to Excel
echo "2. Exporting to Excel..."
curl -s -o "test-export.xlsx" "${API_URL}/compass/${REPORT_ID}/export/excel"
if [ -f "test-export.xlsx" ]; then
    echo "✓ Excel export successful"
    ls -lh test-export.xlsx
else
    echo "✗ Excel export failed"
fi

# 3. Export to Word
echo "3. Exporting to Word..."
curl -s -o "test-export.docx" "${API_URL}/compass/${REPORT_ID}/export/word"
if [ -f "test-export.docx" ]; then
    echo "✓ Word export successful"
    ls -lh test-export.docx
else
    echo "✗ Word export failed"
fi

echo "Data flow test complete!"
```

### Frontend Testing

**Steps to verify UI:**

1. Start frontend:
```bash
cd frontend
npm install
npm start
```

2. Navigate to compass wizard:
   - Go to http://localhost:4200
   - Create new compass
   - Step 1: Select household (Bodien)
   - Step 2: Sync data (verify status indicators)
   - Step 3: Review data
   - Step 4: Export (test Excel and Word downloads)

3. **Verify loading states**:
   - Click export button
   - Spinner should show
   - After download starts, spinner should DISAPPEAR (finalize() fix)
   - Button should re-enable

---

## Step-by-Step Implementation

### Phase 1: Database Setup

1. **Create Alembic migrations directory**:
```bash
mkdir -p backend/migrations/versions
```

2. **Copy migration files** from reference implementation:
   - `a67ada37734d_create_schemas.py`
   - `5088a3720060_core_compass_data_model.py`
   - `840f604eb58b_unified_model_dbml_v2.py`
   - `d4e5f6a7b890_add_external_ids_to_models.py`

3. **Run migrations**:
```bash
cd backend
alembic upgrade head
```

4. **Verify schema**:
```sql
\dn  -- List schemas
\dt external_data.*  -- List external_data tables
\dt compass.*  -- List compass tables
```

### Phase 2: Backend Models

1. **Create model files** matching structure:
```
backend/src/db/models/
├── external_data/
│   ├── __init__.py
│   ├── households.py
│   ├── persons.py
│   ├── accounts.py
│   └── meetings.py
├── compass/
│   ├── __init__.py
│   └── snapshots.py
└── auth/
    ├── __init__.py
    └── users.py
```

2. **Key patterns**:
   - All PKs are UUID: `Column(UUID(as_uuid=True), primary_key=True)`
   - Use `__table_args__ = {"schema": "schema_name"}`
   - Add proper indexes and foreign keys

### Phase 3: Services

1. **CompassService** (`backend/src/services/compass.py`):
   - Implement `generate_compass(meeting_id)`
   - Build nested JSONB payload
   - Save to `compass.snapshots`

2. **ExcelExportService** (`backend/src/services/excel_export_service.py`):
   - Copy helper methods pattern
   - Implement 6 sheet generation
   - Use openpyxl for formatting

3. **WordExportService** (`backend/src/services/word_export_service.py`):
   - Copy helper methods pattern
   - Implement 7 section generation
   - Use python-docx for formatting

4. **External API Services**:
   - `RedtailService` for CRM integration
   - `OrionService` for portfolio data
   - `EntityResolver` for matching records

### Phase 4: API Endpoints

1. **Create router** (`backend/src/api/v1/router.py`):
   - `/compass/generate` - POST
   - `/compass/{report_id}` - GET
   - `/compass/{report_id}/export/excel` - GET
   - `/compass/{report_id}/export/word` - GET
   - `/compass/{report_id}/sync` - POST
   - `/compass/{report_id}/sync/status` - GET

2. **Add dependencies**:
```python
from fastapi import Depends
from src.services.compass import CompassService
from src.services.excel_export_service import ExcelExportService
from src.services.word_export_service import WordExportService

def get_compass_service() -> CompassService:
    return CompassService()

def get_excel_service() -> ExcelExportService:
    return ExcelExportService()

def get_word_service() -> WordExportService:
    return WordExportService()
```

### Phase 5: Frontend Components

1. **Create compass module**:
```bash
cd frontend/src/app/features
mkdir -p compass/{new-compass-home,new-compass-step-2,new-compass-step-4}
```

2. **Implement step components**:
   - Step 1: Household selection
   - Step 2: Data sync with status indicators
   - Step 3: Data review
   - Step 4: Export with loading states

3. **CRITICAL: Add finalize() operator**:
```typescript
import { finalize } from 'rxjs/operators';

exportExcel(): void {
    this.loading = true;
    this.compassApi.exportExcel(this.compassId)
        .pipe(finalize(() => this.loading = false))
        .subscribe({...});
}
```

4. **Create API service** (`compass.api.ts`):
```typescript
exportExcel(compassId: string): Observable<ArrayBuffer> {
    return this.http.get(
        `${this.apiUrl}/compass/${compassId}/export/excel`,
        { responseType: 'arraybuffer' }
    );
}
```

### Phase 6: Testing

1. **Load test data**:
```bash
psql -d your_database -f bodien_data_cloud.sql
```

2. **Test backend**:
```bash
# Start server
uvicorn src.main:app --reload

# Test endpoints
curl http://localhost:8080/api/v1/compass/423b7952-f0d8-45ea-8514-e5c0e192cd68
curl -o test.xlsx http://localhost:8080/api/v1/compass/423b7952-f0d8-45ea-8514-e5c0e192cd68/export/excel
```

3. **Test frontend**:
```bash
npm start
# Navigate to compass wizard
# Test full flow
```

### Phase 7: Deployment

1. **Update deploy script** (`deployment/deploy.sh`):
   - Add database connection string
   - Configure environment variables
   - Set up Cloud SQL instance connection

2. **Deploy to GCP**:
```bash
export GCP_PROJECT_ID=your-project
./deployment/deploy.sh
```

3. **Run migrations on Cloud SQL**:
```bash
# Connect to Cloud SQL via Cloud SQL Proxy
cloud_sql_proxy -instances=PROJECT:REGION:INSTANCE=tcp:5432

# Run migrations
cd backend
alembic upgrade head
```

4. **Import test data**:
```bash
psql -h localhost -p 5432 -U evexia_user -d evexia -f bodien_data_cloud.sql
```

---

## Common Issues & Solutions

### Issue 1: Stuck Loading Screen After Export

**Problem**: Loading spinner doesn't disappear after export download starts.

**Solution**: Use RxJS `finalize()` operator:

```typescript
// ❌ WRONG - loading never resets on success
exportExcel(): void {
    this.loading = true;
    this.compassApi.exportExcel(this.compassId).subscribe({
        next: (response) => { /* download */ },
        error: (error) => { this.loading = false; }
    });
}

// ✅ CORRECT - finalize always runs
exportExcel(): void {
    this.loading = true;
    this.compassApi.exportExcel(this.compassId)
        .pipe(finalize(() => this.loading = false))
        .subscribe({
            next: (response) => { /* download */ },
            error: (error) => { console.error(error); }
        });
}
```

### Issue 2: Schema Mismatch Between Models and Database

**Problem**: Error "column X does not exist" when querying.

**Root Cause**: Backend models don't match actual database schema.

**Solution**:
1. Always use Alembic migrations, never manual CREATE TABLE
2. Verify models match migration files
3. Check that household_id is UUID, not integer/SERIAL
4. Verify persons table has NO household_id column (use household_members join table)

### Issue 3: Nested Data Extraction Fails

**Problem**: `KeyError` or `IndexError` when accessing nested JSONB.

**Solution**: Use helper methods with try/except:

```python
# ❌ WRONG - will throw errors
client_name = data['household']['clients'][0]['firstName']

# ✅ CORRECT - safe navigation
def _get_client(self, data: Dict[str, Any], index: int = 0) -> Dict[str, Any]:
    try:
        return data.get('household', {}).get('clients', [])[index] or {}
    except (IndexError, KeyError):
        return {}

client = self._get_client(data, 0)
client_name = client.get('firstName', 'N/A')
```

### Issue 4: Export File is Empty or Corrupted

**Problem**: Downloaded Excel/Word file won't open.

**Root Cause**:
1. Response not sent as binary
2. Buffer not seeked to start
3. Wrong Content-Type header

**Solution**:

```python
# ✅ CORRECT Excel export
excel_buffer = await excel_service.generate_excel(snapshot.payload)
excel_buffer.seek(0)  # CRITICAL: Reset buffer position

return Response(
    content=excel_buffer.getvalue(),
    media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    headers={
        "Content-Disposition": f"attachment; filename=compass-{report_id}.xlsx"
    }
)
```

### Issue 5: UUID vs Integer Primary Keys

**Problem**: Foreign key constraint errors with mismatched types.

**Root Cause**: Using `SERIAL` or `INTEGER` instead of `UUID`.

**Solution**:
- ALL primary keys in external_data and compass schemas use UUID
- Use `Column(UUID(as_uuid=True), primary_key=True)`
- In SQL: `'uuid-string'::uuid` not integers
- Generate UUIDs: `gen_random_uuid()` or explicit UUIDs

```sql
-- ❌ WRONG
INSERT INTO households (household_id, name) VALUES (18415, 'Name');

-- ✅ CORRECT
INSERT INTO households (household_id, name)
VALUES ('18415000-0000-0000-0000-000000000000'::uuid, 'Name');
```

### Issue 6: Cloud SQL Migration Fails

**Problem**: Alembic migrations fail on Cloud SQL.

**Solution**:
1. Ensure database connection uses Cloud SQL Unix socket:
   ```
   postgresql://user:pass@/dbname?host=/cloudsql/PROJECT:REGION:INSTANCE
   ```

2. Grant proper permissions:
   ```sql
   GRANT ALL ON SCHEMA external_data TO evexia_user;
   GRANT ALL ON ALL TABLES IN SCHEMA external_data TO evexia_user;
   ```

3. Run migrations from Cloud Run instance or Cloud SQL Proxy

---

## File Reference Summary

### Backend Key Files

**Models**:
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/db/models/external_data/households.py`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/db/models/external_data/persons.py`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/db/models/external_data/accounts.py`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/db/models/compass/snapshots.py`

**Services**:
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/services/compass.py`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/services/excel_export_service.py`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/services/word_export_service.py`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/services/redtail_service.py`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/services/orion_service.py`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/services/entity_resolver.py`

**APIs**:
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/api/v1/router.py`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/src/api/v1/compass_stepfunctions.py`

**Migrations**:
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/migrations/versions/a67ada37734d_create_schemas.py`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/migrations/versions/5088a3720060_core_compass_data_model.py`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/migrations/versions/840f604eb58b_unified_model_dbml_v2.py`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/migrations/versions/d4e5f6a7b890_add_external_ids_to_models.py`

**Step Functions**:
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/step-functions/functions/extract_redtail/handler.py`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/step-functions/functions/consolidate_data/handler.py`

**Test Data**:
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/bodien_data_cloud.sql`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend/cloud_sql_setup.sql`

### Frontend Key Files

**Components**:
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/frontend/src/app/features/compass/new-compass-home/new-compass-home.ts`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/frontend/src/app/features/compass/new-compass-step-2/new-compass-step-2.ts`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/frontend/src/app/features/compass/new-compass-step-2/new-compass-step-2.html`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/frontend/src/app/features/compass/new-compass-step-4/new-compass-step-4.ts`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/frontend/src/app/features/compass/new-compass-step-4/new-compass-step-4.html`

**Services**:
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/frontend/src/app/features/compass/compass.api.ts`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/frontend/src/app/features/compass/compass.interface.ts`

**Deployment**:
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/deployment/deploy.sh`

### Documentation Files Created During Session

- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/MIGRATION_COMPLETE.md`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/FLEXIBLE_FRONTEND_FIX.md`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/FRONTEND_SYNC_COMPLETE.md`
- `/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/REDTAIL_ORION_INTEGRATION.md`

---

## Implementation Checklist

Use this checklist when implementing in ../tai-evexia:

### Database
- [ ] Create Alembic migrations directory
- [ ] Copy migration files for schemas, tables, indexes
- [ ] Run `alembic upgrade head`
- [ ] Verify all tables created with UUID primary keys
- [ ] Load test data (bodien_data_cloud.sql)
- [ ] Verify JSONB payload structure

### Backend Models
- [ ] Create external_data models (households, persons, accounts, meetings)
- [ ] Create compass models (snapshots)
- [ ] Verify all PKs are UUID type
- [ ] Add proper foreign key relationships
- [ ] Create indexes for performance

### Backend Services
- [ ] Implement CompassService with generate_compass()
- [ ] Implement ExcelExportService with helper methods
- [ ] Implement WordExportService with helper methods
- [ ] Implement RedtailService for CRM integration
- [ ] Implement OrionService for portfolio data
- [ ] Implement EntityResolver for record matching
- [ ] Create StepFunctionService for async data sync

### API Endpoints
- [ ] Create /compass/generate endpoint
- [ ] Create /compass/{id} GET endpoint
- [ ] Create /compass/{id}/export/excel endpoint
- [ ] Create /compass/{id}/export/word endpoint
- [ ] Create /compass/{id}/sync endpoint
- [ ] Create /compass/{id}/sync/status endpoint
- [ ] Test all endpoints with Bodien data

### Frontend Components
- [ ] Create compass module structure
- [ ] Implement Step 1: Household selection
- [ ] Implement Step 2: Data sync with status indicators
- [ ] Implement Step 3: Data review
- [ ] Implement Step 4: Export with finalize() operator
- [ ] Create CompassApiService
- [ ] Test full wizard flow

### Testing
- [ ] Load Bodien test data
- [ ] Test backend endpoints with curl
- [ ] Test Excel export (verify 6 sheets)
- [ ] Test Word export (verify 7 sections)
- [ ] Test frontend wizard (all 4 steps)
- [ ] Verify loading states work correctly
- [ ] Test error handling

### Deployment
- [ ] Update deploy.sh with database connection
- [ ] Deploy backend to Cloud Run
- [ ] Deploy frontend to Cloud Run
- [ ] Run migrations on Cloud SQL
- [ ] Import test data to Cloud SQL
- [ ] Verify end-to-end flow in production

---

## Conclusion

This implementation guide provides a complete blueprint for building the Compass Document Generation system. The key principles:

1. **UUID-based architecture** throughout the database
2. **Nested JSONB payloads** as single source of truth
3. **Helper method pattern** for safe data extraction
4. **finalize() operator** for reliable loading states
5. **Alembic migrations** for schema management
6. **Step-by-step wizard** for intuitive UX

By following this guide and referencing the provided file paths, another Claude instance (or developer) can replicate this system in the ../tai-evexia repository with confidence.

**Total implementation time estimate**: 2-3 days for experienced developer, 1 week for complete system with testing and deployment.
