# Compass Workflow Changes - Assessment

Based on the transcript review, here are the required changes to the Compass workflow.

## Current Flow vs New Flow

### Current Implementation
```
Step 1: Client Selection (new-compass-step-1)
  ↓
Step 2: Data Sync Status (new-compass-step-2)
  ↓
Step 3: Document Editor (new-compass-step-3)
  ↓
Step 4: Export Options (new-compass-step-4)
```

### New Flow Requirements
```
Step 1: Client Selection ✅ (No changes)
  ↓
Step 2: Global Data Management 🔄 (NEEDS REDESIGN)
  ↓
Step 3: Meeting Preparation ✅ (Correct focus)
  ↓
Step 4: Preview & Export 🔄 (MAJOR CHANGES)
```

---

## Detailed Changes Required

### 1. Step 2: Data Sync → Global Data Management

**Current Purpose**: Shows sync status cards
**New Purpose**: Global data collection and validation tool

#### Changes Needed:

**A. Data Sources (Persistent/Reusable):**
- ✅ Redtail CRM sync (already exists)
- ✅ Orion Portfolio sync (already exists)
- 🆕 Import from meeting notes
- 🆕 Import from previous Compass documents
- 🆕 Manual data override/correction

**B. UI Changes:**
```
Current: new-compass-step-2.html
├── Shows sync cards with status
└── Hidden "Sync All Sources" button

New Requirements:
├── Keep sync cards for Redtail/Orion
├── Add import section for:
│   ├── Meeting notes upload/paste
│   ├── Previous Compass document selector
│   └── Manual data entry/override
└── Add data validation summary:
    ├── Show which fields are populated
    ├── Highlight missing critical data
    └── Allow corrections before proceeding
```

**C. Data Persistence:**
- This data should be stored at the HOUSEHOLD level, not per-meeting
- When user returns to edit another Compass for same client:
  - Pre-populate with last known data
  - Show "last updated" timestamps
  - Allow incremental updates

#### Implementation Impact:
- **Backend**:
  - `household.service.ts` - Add methods to store/retrieve persistent client data
  - `compass.api.ts` - Update to handle household-level data storage

- **Frontend**:
  - `new-compass-step-2.ts` - Add import functionality
  - `new-compass-step-2.html` - Add UI for imports and validation

**Priority**: Medium (Iteration 2)

---

### 2. Step 3: Document Editor → Meeting Preparation

**Current Status**: ✅ Already correct
**Purpose**: Meeting-specific preparation

#### Confirmation:
The document-editor (`new-compass-step-3`) is already focused on:
- Meeting-specific sections (last meeting recap, next meeting, etc.)
- Client-specific prep for THIS meeting
- Uses data from Step 2 as foundation

**No changes required** - just ensure it's clear this is for meeting prep, not data validation.

---

### 3. Step 4: Export → Preview & Export (MAJOR CHANGES)

**Current Purpose**: Export selection screen
**New Purpose**: Preview documents + Export options

#### Changes Needed:

**A. Two-Tab Preview System:**
```
Current: Export selection cards (Excel, PDF, Email)

New Requirements:
┌─────────────────────────────────────────────┐
│  [Compass 2.0] [Compass 1.0]  ← Tabs       │
├─────────────────────────────────────────────┤
│                                             │
│   Preview of selected document version     │
│   (Emulates look and feel of actual doc)  │
│                                             │
└─────────────────────────────────────────────┘

Actions:
├── Edit Document (go back to Step 3)
├── Export Word ← Changed from PDF
├── Export Excel ← Keep
└── Export Both ← New option
```

**B. Export Format Changes:**
- ❌ Remove: PDF export (or mark as "Coming Soon")
- ✅ Keep: Excel export
- 🔄 Change: Add Word export (primary format)
- 🆕 Add: "Export Both" option (Word + Excel together)

**C. Preview Details:**
- **Tab 1 - Compass 2.0**:
  - New format/layout
  - Modern design
  - Enhanced sections

- **Tab 2 - Compass 1.0**:
  - Legacy format for validation
  - Allows comparison
  - Ensures nothing was missed in transition

**D. Navigation:**
- ✅ Must allow going BACK to Step 3 (Edit Document button exists)
- Preview is where user first sees Compass 1.0 resemblance
- If issues found in preview, can edit and re-preview

#### Implementation Impact:

**Frontend Changes:**
```
new-compass-step-4.html:
├── Replace export cards with:
│   ├── Tab component (Compass 2.0 / 1.0)
│   ├── Preview iframe or component
│   └── Export button group (Word, Excel, Both)
└── Keep "Edit Document" button for going back

new-compass-step-4.ts:
├── Add tab state management
├── Add preview rendering logic
├── Update export methods:
│   ├── exportWord() ← New
│   ├── exportExcel() ← Keep
│   └── exportBoth() ← New
└── Remove exportPDF() and emailDocument()
```

**Backend Changes:**
```
compass.py (backend/src/api/v1/endpoints/):
├── Add Word export endpoint:
│   └── POST /compass/{session_id}/export/word
├── Keep Excel export endpoint:
│   └── GET /compass/{session_id}/export/excel
└── Add both export endpoint:
    └── POST /compass/{session_id}/export/both
```

**Priority**: High (Iteration 1 - Critical for demo)

---

## Data Flow Clarification

### Global Data (Step 2) → Persistent
```
Household Data Storage:
├── Demographics (Redtail)
├── Portfolio (Orion)
├── Historical notes
└── Previous Compass data

Persists across multiple Compass sessions
Updated incrementally over time
```

### Meeting Data (Step 3) → Session-Specific
```
Compass Session Data:
├── Meeting-specific notes
├── Today's agenda
├── Topics to discuss
└── Next meeting plans

Unique to each Compass generation
Builds upon global data from Step 2
```

---

## Technical Considerations

### 1. Word Export Implementation
```python
# Backend option 1: python-docx
from docx import Document

# Backend option 2: LibreOffice headless conversion
# Convert HTML → DOCX using LibreOffice

# Recommendation: Use python-docx for better control
```

### 2. Dual Preview System
```typescript
// Frontend approach 1: Separate components
<mat-tab-group>
  <mat-tab label="Compass 2.0">
    <app-compass-v2-preview [data]="compassData" />
  </mat-tab>
  <mat-tab label="Compass 1.0">
    <app-compass-v1-preview [data]="compassData" />
  </mat-tab>
</mat-tab-group>

// Frontend approach 2: Single component with template switching
<app-compass-preview
  [data]="compassData"
  [version]="selectedVersion"
/>
```

### 3. Data Persistence Strategy
```typescript
// Store household-level data separately from session data
interface HouseholdData {
  household_id: string;
  demographics: Demographics;
  portfolio: Portfolio;
  last_updated: timestamp;
  source: 'redtail' | 'orion' | 'manual' | 'imported';
}

interface CompassSession {
  session_id: string;
  household_id: string;  // Links to HouseholdData
  meeting_date: date;
  meeting_notes: string;
  agenda: string[];
  // ... other meeting-specific fields
}
```

---

## Implementation Timeline

### Iteration 1 (High Priority) - Target: Feb 10
- ✅ Preview page with two tabs (Compass 2.0 / 1.0)
- ✅ Word export functionality
- ✅ Export Both option
- ✅ Basic preview rendering

### Iteration 2 (Medium Priority) - Target: End of Feb
- 🔄 Enhanced Step 2 with import functionality
- 🔄 Meeting notes import
- 🔄 Previous Compass document import
- 🔄 Data validation summary
- 🔄 Household-level data persistence

### Future Considerations
- Manual data override UI
- Data conflict resolution
- Historical data tracking
- Audit trail for data changes

---

## Questions for Clarification

1. **Word Export Format:**
   - Should Compass 2.0 and 1.0 be in separate Word documents?
   - Or single document with both versions?

2. **Preview Fidelity:**
   - Should preview be exact WYSIWYG?
   - Or approximate representation?

3. **Data Import:**
   - What format for meeting notes? (Text, PDF, structured data?)
   - What format for previous Compass? (Excel, Word, JSON?)

4. **Data Validation:**
   - What are the "critical" fields that must be populated?
   - Should we block proceeding to Step 3 if data is incomplete?

---

## Files to Modify

### High Priority (Iteration 1):
```
app/src/app/features/compass/
├── new-compass-step-4/
│   ├── new-compass-step-4.html ← Major redesign
│   ├── new-compass-step-4.scss ← New tab styles
│   └── new-compass-step-4.ts ← Add preview logic
└── (new) compass-preview/
    ├── compass-v1-preview.component.ts ← New
    ├── compass-v2-preview.component.ts ← New
    └── preview.scss ← New

backend/src/api/v1/endpoints/
└── compass.py ← Add Word export endpoint
```

### Medium Priority (Iteration 2):
```
app/src/app/features/compass/
├── new-compass-step-2/
│   ├── new-compass-step-2.html ← Add import UI
│   └── new-compass-step-2.ts ← Add import logic
└── (new) data-import/
    ├── meeting-notes-import.component.ts ← New
    └── compass-import.component.ts ← New

app/src/app/features/households/
└── household.service.ts ← Add persistent data methods

backend/src/api/v1/endpoints/
├── household.py ← Add household data endpoints
└── compass.py ← Add import endpoints
```

---

## Summary

The key insight from the transcript is the **separation of concerns**:

1. **Step 2** = Global, persistent client data (not meeting-specific)
2. **Step 3** = Meeting preparation (session-specific)
3. **Step 4** = Preview both versions + export options

This architectural change makes the tool more reusable and aligns with how advisors actually work - they maintain ongoing client data and prepare specific meetings using that foundation.

**Next Steps:**
1. Review this assessment
2. Prioritize changes (I recommend starting with Step 4 changes for demo)
3. Create detailed tickets for each component
4. Begin implementation iteration 1
