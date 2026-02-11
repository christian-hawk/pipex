# Compass Workflow - Visual Diagram

## Current vs New Architecture

### CURRENT FLOW (As Implemented)
```
┌─────────────────────────────────────────────────────────────────┐
│                         STEP 1: Client Selection                │
│  - Search for household                                        │
│  - Select client                                               │
└─────────────────────────────────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────┐
│                    STEP 2: Data Sync Status                     │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐                 │
│  │ Redtail   │  │  Orion    │  │  Other    │                 │
│  │   Sync    │  │   Sync    │  │  Sources  │                 │
│  └───────────┘  └───────────┘  └───────────┘                 │
│  Shows sync cards with status badges                           │
└─────────────────────────────────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────┐
│                   STEP 3: Document Editor                       │
│  Meeting prep interface with all sections:                     │
│  - Client info, household info, estate info                    │
│  - Meeting topics, agenda, notes                               │
│  - Tax info, wealth journey, etc.                              │
└─────────────────────────────────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────┐
│                    STEP 4: Export Options                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐           │
│  │    Excel    │  │     PDF     │  │    Email    │           │
│  │   Export    │  │   Export    │  │   Export    │           │
│  └─────────────┘  └─────────────┘  └─────────────┘           │
│  Choose export format                                          │
└─────────────────────────────────────────────────────────────────┘
```

### NEW FLOW (Required Changes)
```
┌─────────────────────────────────────────────────────────────────┐
│                    STEP 1: Client Selection                     │
│  ✅ No changes needed                                           │
└─────────────────────────────────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────┐
│              STEP 2: Global Data Management 🔄                  │
│                                                                 │
│  PERSISTENT DATA (Household Level):                            │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌───────────┐  │
│  │ Redtail   │  │  Orion    │  │  Meeting  │  │ Previous  │  │
│  │   CRM     │  │ Portfolio │  │   Notes   │  │ Compass   │  │
│  │   Sync    │  │   Sync    │  │  Import   │  │  Import   │  │
│  └───────────┘  └───────────┘  └───────────┘  └───────────┘  │
│                                                                 │
│  DATA VALIDATION SUMMARY:                                      │
│  ✓ Demographics complete       ⚠ Estate info missing          │
│  ✓ Portfolio synced           ✓ Tax info complete             │
│  ⚠ Emergency contacts needed   ✓ Professional team complete   │
│                                                                 │
│  [Manual Override Available]  [Last Updated: 2/1/2026]        │
└─────────────────────────────────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────┐
│                STEP 3: Meeting Preparation ✅                   │
│  SESSION-SPECIFIC DATA:                                        │
│  - Today's meeting agenda                                      │
│  - Meeting-specific notes                                      │
│  - Topics to discuss                                           │
│  - Next meeting plans                                          │
│                                                                 │
│  (Uses global data from Step 2 as foundation)                 │
└─────────────────────────────────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────┐
│                STEP 4: Preview & Export 🔄                      │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  [Compass 2.0] [Compass 1.0]  ← Tab Selector             │ │
│  ├───────────────────────────────────────────────────────────┤ │
│  │                                                           │ │
│  │              DOCUMENT PREVIEW                             │ │
│  │                                                           │ │
│  │  (Emulates look and feel of actual document)            │ │
│  │                                                           │ │
│  │  Compass 2.0: Modern layout with enhanced sections       │ │
│  │  Compass 1.0: Legacy format for validation               │ │
│  │                                                           │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  ACTIONS:                                                      │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐              │
│  │    Edit    │  │   Export   │  │   Export   │              │
│  │  Document  │  │   Word     │  │   Excel    │              │
│  │   (Back)   │  │            │  │            │              │
│  └────────────┘  └────────────┘  └────────────┘              │
│                   ┌────────────┐                              │
│                   │   Export   │                              │
│                   │    Both    │                              │
│                   └────────────┘                              │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Architecture

### Current: Single Data Store
```
┌─────────────────────────────────────┐
│      Compass Session Data           │
│                                     │
│  - All data mixed together          │
│  - No distinction between:          │
│    • Persistent client data         │
│    • Meeting-specific data          │
│                                     │
│  Problem: Data not reusable         │
└─────────────────────────────────────┘
```

### New: Separated Data Stores
```
┌─────────────────────────────────────┐
│      Household Data (Persistent)    │
│                                     │
│  - Demographics                     │
│  - Portfolio summary                │
│  - Contact information              │
│  - Estate details                   │
│  - Professional team                │
│                                     │
│  Reused across all meetings         │
└─────────────────────────────────────┘
              ↓ (Links to)
┌─────────────────────────────────────┐
│    Compass Session (Meeting)        │
│                                     │
│  - Meeting date & time              │
│  - Meeting agenda                   │
│  - Meeting notes                    │
│  - Topics discussed                 │
│  - Next meeting plan                │
│                                     │
│  Unique per meeting                 │
└─────────────────────────────────────┘
```

---

## User Journey Comparison

### CURRENT: Linear, Data Entry Focus
```
User Flow:
1. Select client
2. Wait for sync → Review status badges
3. Fill in meeting prep form
4. Choose export format → Download
```

**Problem**: Every Compass starts from scratch, data sync is passive

### NEW: Reusable Data, Preview Focus
```
User Flow:
1. Select client
2. Review/update persistent data → Import from notes/previous Compass
3. Fill in TODAY's meeting prep (data pre-populated)
4. Preview BOTH versions → Compare → Export

         ↑─────────────────┘
         Can go back if preview shows issues
```

**Benefit**:
- First Compass takes time (data collection)
- Subsequent Compass sessions are faster (data reused)
- Preview prevents errors
- Dual format supports validation

---

## Technical Data Model

### Current Schema
```sql
compass_sessions
├── id
├── household_id
├── created_at
└── data (JSONB) ← Everything mixed together
    ├── client_name
    ├── demographics
    ├── portfolio
    ├── meeting_notes
    └── ... everything
```

### New Schema
```sql
-- Persistent household data
household_data
├── id
├── household_id (FK)
├── last_updated
├── data_source (redtail|orion|manual|imported)
└── data (JSONB)
    ├── demographics
    ├── portfolio
    ├── contacts
    ├── estate_info
    └── professional_team

-- Meeting-specific data
compass_sessions
├── id
├── household_id (FK)
├── household_data_snapshot_id (FK) ← Which version used
├── meeting_date
├── created_at
└── meeting_data (JSONB)
    ├── agenda
    ├── topics
    ├── notes
    ├── recap
    └── next_meeting
```

---

## Preview System Architecture

### Compass 2.0 Preview
```
┌────────────────────────────────────┐
│  NEW FORMAT                        │
│                                    │
│  • Modern card-based layout        │
│  • Interactive sections            │
│  • Enhanced visualizations         │
│  • Better mobile support           │
│                                    │
│  Export: Word, Excel               │
└────────────────────────────────────┘
```

### Compass 1.0 Preview
```
┌────────────────────────────────────┐
│  LEGACY FORMAT (Validation)        │
│                                    │
│  • Traditional table layout        │
│  • Matches original design         │
│  • For comparison/validation       │
│  • Ensures nothing missed          │
│                                    │
│  Export: Excel (primary)           │
└────────────────────────────────────┘
```

### Use Case: Transition Period
```
Advisor workflow during transition:
1. Create Compass using new system (2.0)
2. Switch to 1.0 tab to verify
3. "Does this match my old Compass?"
4. If yes → Export 2.0
5. If no → Go back and fix
6. Eventually → Stop using 1.0 tab
```

---

## Implementation Phases

### Phase 1: Preview & Export (Week 1)
```
Priority: HIGH (Demo Critical)

┌─────────────────────────────────────┐
│  Step 4 Redesign                   │
│  • Add tab component               │
│  • Create preview components       │
│  • Add Word export                 │
│  • Add "Export Both" option        │
└─────────────────────────────────────┘

Files: 4-5 components, 2-3 backend endpoints
Time: 3-4 days
```

### Phase 2: Data Management (Week 2-3)
```
Priority: MEDIUM (User Experience)

┌─────────────────────────────────────┐
│  Step 2 Redesign                   │
│  • Add import functionality        │
│  • Create validation summary       │
│  • Add household data persistence  │
└─────────────────────────────────────┘

Files: 6-8 components, 4-6 backend endpoints
Time: 5-7 days
```

### Phase 3: Polish (Week 4)
```
Priority: LOW (Nice to Have)

┌─────────────────────────────────────┐
│  Enhancements                      │
│  • Manual data override UI         │
│  • Conflict resolution             │
│  • Historical tracking             │
│  • Audit trail                     │
└─────────────────────────────────────┘

Files: Various improvements
Time: 3-5 days
```

---

## Key Takeaways

### 1. Separation of Concerns
```
BEFORE: All data = meeting data
AFTER:  Global data + meeting data
        (Reusable)   (Session-specific)
```

### 2. Preview-First Approach
```
BEFORE: Export → Hope it's correct
AFTER:  Preview → Verify → Export
        (Can go back if wrong)
```

### 3. Dual Format Support
```
BEFORE: One format only
AFTER:  2.0 (new) + 1.0 (validation)
        (Smooth transition)
```

### 4. Better Data Reuse
```
BEFORE: Re-enter data every meeting
AFTER:  Enter once, reuse forever
        (Update only what changed)
```
