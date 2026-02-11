# Step 2 Migration Plan - Precise Field Mapping

## Current State Analysis

### What Happens Now (Step 2)

**File**: `app/src/app/features/compass/new-compass-step-2/new-compass-step-2.ts`

**Current Flow**:
```
1. Component loads
2. Shows 3 sync cards (Redtail, Orion, Schwab) with "Loading..." status
3. Executes Step Functions in background (lines 135-140)
4. Step Functions returns result with demographics + portfolio data
5. Data is AUTOMATICALLY processed and merged into compass (lines 162-246)
6. Emits compass to parent → User goes to Step 3
7. User NEVER SEES OR EDITS this data
```

**Problem**:
- ❌ User cannot review extracted data
- ❌ User cannot correct errors
- ❌ User cannot fill in missing fields
- ❌ No data validation step

---

## Data Flow Analysis

### Data Coming FROM Step Functions

**Source**: Backend `/api/v1/compass-local/create` or `/api/v1/compass-pipeline/create`

**Returns** (from line 162-180 in new-compass-step-2.ts):
```typescript
result = {
  demographics: {
    client_name: string,           // From Redtail
    spouse_name: string,            // From Redtail
    client_dob: string,             // From Redtail
    spouse_dob: string,             // From Redtail
    phone: string,                  // From Redtail
    email: string,                  // From Redtail
    address: string,                // From Redtail
    client_since: string,           // From Redtail
    emergency_contact: string,      // From Redtail UDFs
    trusted_contact: string,        // From Redtail UDFs
    poa_financial: string,          // From Redtail UDFs
    poa_healthcare: string,         // From Redtail UDFs
    beneficiaries: string,          // From Redtail UDFs
    estate_docs_location: string,   // From Redtail UDFs
    cpa_name: string,               // From Redtail
    attorney_name: string,          // From Redtail
    insurance_agent: string,        // From Redtail
    last_review_date: string,       // From Redtail
    next_review_date: string,       // From Redtail
    notes: string,                  // From Redtail notes
    tags: string[],                 // From Redtail
    category: string,               // From Redtail
    status: string                  // From Redtail
  },
  portfolio: {
    aum_total: number,              // From Orion
    qualified_balance: number,      // From Orion
    non_qualified_balance: number,  // From Orion
    account_count: number,          // From Orion
    accounts: [{
      account_id: string,
      account_name: string,
      account_type: string,
      balance: number,
      qualified: boolean,
      owner: string
    }],
    performance: {
      ytd_return: number,
      trailing_1yr: number,
      trailing_3yr: number
    }
  },
  accounts: [...],  // Same as portfolio.accounts
  metadata: {
    meeting_id: string,
    trigger_type: string,
    consolidation_timestamp: string
  }
}
```

---

## Field Mapping: Step Functions → Compass Interface

### Demographics Fields (23 fields from Redtail)

| Step Functions Field | Maps To Compass Interface | Editable? | Required? |
|---------------------|---------------------------|-----------|-----------|
| `demographics.client_name` | `household.clients[0].firstName` + `lastName` | ✅ YES | ✅ YES |
| `demographics.spouse_name` | `household.clients[1].firstName` + `lastName` | ✅ YES | ⚪ No |
| `demographics.client_dob` | `household.clients[0].dateOfBirth` | ✅ YES | ✅ YES |
| `demographics.spouse_dob` | `household.clients[1].dateOfBirth` | ✅ YES | ⚪ No |
| `demographics.phone` | *(Not in interface - needs adding)* | ✅ YES | ✅ YES |
| `demographics.email` | `household.clients[0].email` | ✅ YES | ✅ YES |
| `demographics.address` | *(Not in interface - needs adding)* | ✅ YES | ✅ YES |
| `demographics.client_since` | *(Not in interface - needs adding)* | ✅ YES | ⚪ No |
| `demographics.emergency_contact` | *(Not in interface - needs adding)* | ✅ YES | ⚠️ IMPORTANT |
| `demographics.trusted_contact` | `household.estatePlan.trustedContacts[].name` | ✅ YES | ⚠️ IMPORTANT |
| `demographics.poa_financial` | `household.estatePlan.powerOfAttorney.hasFinancialPOA` | ✅ YES | ⚠️ IMPORTANT |
| `demographics.poa_healthcare` | *(Not in interface - needs adding)* | ✅ YES | ⚠️ IMPORTANT |
| `demographics.beneficiaries` | `household.accounts[].beneficiaries` | ✅ YES | ⚠️ IMPORTANT |
| `demographics.estate_docs_location` | *(Not in interface - needs adding)* | ✅ YES | ⚪ No |
| `demographics.cpa_name` | *(Not in interface - needs adding)* | ✅ YES | ⚪ No |
| `demographics.attorney_name` | *(Not in interface - needs adding)* | ✅ YES | ⚪ No |
| `demographics.insurance_agent` | *(Not in interface - needs adding)* | ✅ YES | ⚪ No |
| `demographics.last_review_date` | *(Not in interface - needs adding)* | ✅ YES | ⚪ No |
| `demographics.next_review_date` | `meeting.nextMeeting.date` | ✅ YES | ⚪ No |
| `demographics.notes` | `household.taxAndAccountingNotes` | ✅ YES | ⚪ No |
| `demographics.tags` | *(Not in interface - needs adding)* | ✅ YES | ⚪ No |
| `demographics.category` | *(Not in interface - needs adding)* | ✅ YES | ⚪ No |
| `demographics.status` | `status` | ⚪ NO | ⚪ No |

### Portfolio Fields (from Orion)

| Step Functions Field | Maps To Compass Interface | Editable? | Required? |
|---------------------|---------------------------|-----------|-----------|
| `portfolio.aum_total` | `household.netWorth.amount` | ⚪ NO (calculated) | ⚪ No |
| `portfolio.qualified_balance` | *(Calculated from accounts)* | ⚪ NO (calculated) | ⚪ No |
| `portfolio.non_qualified_balance` | *(Calculated from accounts)* | ⚪ NO (calculated) | ⚪ No |
| `portfolio.account_count` | *(Calculated from accounts)* | ⚪ NO (calculated) | ⚪ No |
| `portfolio.accounts[]` | `household.accounts[]` | ⚪ NO (display only) | ✅ YES |

---

## Missing Fields in Compass Interface

**Need to ADD to `compass.interface.ts`**:

```typescript
export interface iCompass extends IObjectKeys {
  // ... existing fields ...
  household?: {
    // ... existing fields ...

    // NEW FIELDS TO ADD:
    contactInfo?: {
      phone?: string;              // demographics.phone
      email?: string;              // (already exists in clients[])
      address?: string;            // demographics.address
      clientSince?: string;        // demographics.client_since
    };

    emergencyContact?: {
      name?: string;               // demographics.emergency_contact
      relationship?: string;
      phone?: string;
    };

    estatePlan?: {
      // ... existing fields ...

      // NEW FIELDS:
      healthcarePOA?: string;      // demographics.poa_healthcare
      estateDocsLocation?: string; // demographics.estate_docs_location
    };

    professionalTeam?: {
      cpaName?: string;            // demographics.cpa_name
      attorneyName?: string;       // demographics.attorney_name
      insuranceAgent?: string;     // demographics.insurance_agent
    };

    servicing?: {
      lastReviewDate?: string;     // demographics.last_review_date
      nextReviewDate?: string;     // demographics.next_review_date
    };

    tags?: string[];               // demographics.tags
    category?: string;             // demographics.category
  };
}
```

---

## Proposed Step 2 UI Structure

### Section 1: Data Sources (Top - Collapsed by default)

```
┌─────────────────────────────────────────────────────┐
│ ▶ Data Sources (Click to expand)                   │
└─────────────────────────────────────────────────────┘

When expanded:
┌─────────────────────────────────────────────────────┐
│ ▼ Data Sources                                      │
├─────────────────────────────────────────────────────┤
│ Redtail CRM:     ✓ Synced (23 fields imported)     │
│ Orion Advisor:   ✓ Synced (Portfolio data loaded)  │
│ Schwab:          ⏳ Not configured                  │
│                                                      │
│ [📤 Import from Meeting Notes]                      │
│ [📤 Import from Previous Compass]                   │
│ [🔄 Refresh Sources]                                │
└─────────────────────────────────────────────────────┘
```

### Section 2: Data Validation Form (Main Content)

**Sub-section A: Basic Information** (8 fields - REQUIRED)
```
┌─────────────────────────────────────────────────────────────┐
│ Basic Information                                           │
├─────────────────────────┬───────────────────────────────────┤
│ Client Name *           │ [John Doe            ]  ✏️  📍    │
│                         │ Source: Redtail • Last sync: 2hrs │
│ Spouse Name             │ [Jane Doe            ]  ✏️  📍    │
│ Client DOB *            │ [MM/DD/YYYY          ]  📅  📍    │
│ Spouse DOB              │ [MM/DD/YYYY          ]  📅  📍    │
│ Phone *                 │ [(555) 123-4567      ]  ✏️  📍    │
│ Email *                 │ [john@email.com      ]  ✏️  📍    │
│ Address *               │ [123 Main St...      ]  ✏️  📍    │
│ Client Since            │ [MM/DD/YYYY          ]  📅  📍    │
└─────────────────────────┴───────────────────────────────────┘
```

**Sub-section B: Important Contacts** (7 fields - IMPORTANT)
```
┌─────────────────────────────────────────────────────────────┐
│ Important Contacts                                          │
├─────────────────────────┬───────────────────────────────────┤
│ Emergency Contact ⚠️    │ [John Jr. - Son      ]  ✏️  📍    │
│ Trusted Contact ⚠️      │ [Jane Smith          ]  ✏️  📍    │
│ POA Financial ⚠️        │ [John Jr.            ]  ✏️  📍    │
│ POA Healthcare ⚠️       │ [Jane Doe            ]  ✏️  📍    │
│ Beneficiaries ⚠️        │ [Spouse 50%, Kids... ]  ✏️  📍    │
│ Estate Docs Location    │ [Home safe           ]  ✏️  📍    │
└─────────────────────────┴───────────────────────────────────┘
```

**Sub-section C: Professional Team** (3 fields)
```
┌─────────────────────────────────────────────────────────────┐
│ Professional Team                                           │
├─────────────────────────┬───────────────────────────────────┤
│ CPA Name                │ [Smith & Associates  ]  ✏️  📍    │
│ Attorney Name           │ [Johnson Law Firm    ]  ✏️  📍    │
│ Insurance Agent         │ [State Farm - Bob    ]  ✏️  📍    │
└─────────────────────────┴───────────────────────────────────┘
```

**Sub-section D: Servicing** (2 fields)
```
┌─────────────────────────────────────────────────────────────┐
│ Servicing Information                                       │
├─────────────────────────┬───────────────────────────────────┤
│ Last Review Date        │ [10/15/2024          ]  📅  📍    │
│ Next Review Date        │ [04/15/2025          ]  📅  📍    │
└─────────────────────────┴───────────────────────────────────┘
```

**Sub-section E: Notes & Classification** (3 fields)
```
┌─────────────────────────────────────────────────────────────┐
│ Notes & Classification                                      │
├─────────────────────────┬───────────────────────────────────┤
│ Notes                   │ [Prefers quarterly...] ✏️  📍     │
│                         │ (Large textarea)                  │
│ Tags                    │ [VIP] [Tax Sensitive] [+] 📍      │
│ Category                │ [Dropdown: Retirement] ✏️  📍     │
└─────────────────────────┴───────────────────────────────────┘
```

**Sub-section F: Portfolio Summary** (READ-ONLY from Orion)
```
┌─────────────────────────────────────────────────────────────┐
│ Portfolio Summary (from Orion) - Read Only                  │
├─────────────────────────┬───────────────────────────────────┤
│ Total AUM               │ $1,062,570.00                     │
│ Qualified Balance       │ $847,230.00                       │
│ Non-Qualified Balance   │ $215,340.00                       │
│ Account Count           │ 2 accounts                        │
│                         │                                   │
│ Accounts:                                                   │
│ • IRA Account - $847,230.00 (Qualified)                    │
│ • Roth IRA - $215,340.00 (Qualified)                       │
│                         │                                   │
│ Performance:                                                │
│ • YTD Return: 12.4%                                        │
│ • 1-Year: 15.6%                                            │
│ • 3-Year: 8.9%                                             │
└─────────────────────────────────────────────────────────────┘
```

### Section 3: Action Buttons (Bottom)

```
┌─────────────────────────────────────────────────────────────┐
│ Data Completeness:                                          │
│ ✅ Basic Information: Complete (8/8)                        │
│ ⚠️ Important Contacts: Incomplete (5/7) - Missing 2 fields  │
│ ✅ Professional Team: Complete (3/3)                        │
│ ✅ Portfolio: Synced from Orion                             │
│                                                              │
│ Last Updated: 2/9/2026 12:30 PM                             │
│ Changes: 3 fields manually edited                           │
│                                                              │
│ [⬅️ Back]  [💾 Save Draft]  [➡️ Continue to Meeting Prep]  │
└─────────────────────────────────────────────────────────────┘
```

---

## Icons Legend

- ✏️ = Editable text field
- 📅 = Date picker
- 📍 = Data source indicator (hover shows: "From Redtail • Synced 2hrs ago")
- ✓ = Field is complete
- ⚠️ = Important field (should be filled)
- * = Required field

---

## Implementation Impact Analysis

### Files to Modify

#### 1. **Compass Interface** (Add missing fields)
**File**: `app/src/app/features/compass/compass.interface.ts`
- Add `contactInfo`, `emergencyContact`, `professionalTeam`, `servicing`, `tags`, `category`
- Estimated: **30 lines of code**

#### 2. **Step 2 Component** (Major refactor)
**File**: `app/src/app/features/compass/new-compass-step-2/new-compass-step-2.ts`

**Changes**:
- Keep current `load()` and `createCompass()` logic ✅
- CHANGE: Instead of immediately emitting compass, STORE it in component state
- ADD: `compassData` property to hold extracted data
- ADD: `editedFields` property to track manual edits
- ADD: Methods for editing fields
- CHANGE: Only emit when user clicks "Continue"

**Current line 153**:
```typescript
this.onCompassCreated.emit(mergedCompass);  // ❌ Remove this
this.setSync();
```

**New approach**:
```typescript
// Store data for editing instead of immediately emitting
this.compassData = mergedCompass;
this.showValidationForm = true;
this.setSync();
```

**Estimated**: **200 lines of code** (add edit methods, save logic)

#### 3. **Step 2 HTML Template** (Complete redesign)
**File**: `app/src/app/features/compass/new-compass-step-2/new-compass-step-2.html`

**Current** (6 lines):
```html
<app-window title="Data Sync Status" ...>
  <div class="sources">
    @for (sync of syncCards; track $index) {
      <app-sync-card [data]="sync" />
    }
  </div>
</app-window>
```

**New** (estimated **300+ lines**):
```html
<app-window title="Data Validation" ...>
  <!-- Data Sources section (collapsible) -->
  <div class="data-sources" ...>
    <!-- Sync cards + import buttons -->
  </div>

  <!-- Validation Form -->
  @if(compassData) {
    <form #validationForm="ngForm">
      <!-- Section A: Basic Information -->
      <div class="validation-section">
        <h3>Basic Information</h3>
        <div class="field-row">
          <label>Client Name *</label>
          <input [(ngModel)]="compassData.household.clients[0].firstName"
                 name="clientName" required />
          <!-- Data source indicator -->
        </div>
        <!-- ... 22 more field rows ... -->
      </div>

      <!-- Section B: Important Contacts -->
      <!-- Section C: Professional Team -->
      <!-- Section D: Servicing -->
      <!-- Section E: Notes -->
      <!-- Section F: Portfolio (read-only) -->
    </form>

    <!-- Action buttons -->
    <div class="actions">
      <button (click)="goBack()">Back</button>
      <button (click)="saveDraft()">Save Draft</button>
      <button (click)="continueToEditor()">Continue</button>
    </div>
  }
</app-window>
```

#### 4. **Step 2 SCSS** (Add form styling)
**File**: `app/src/app/features/compass/new-compass-step-2/new-compass-step-2.scss`
- Form layout styles
- Field grouping
- Data source indicators
- Validation states
- **Estimated**: **200 lines of code**

#### 5. **Backend** (Update compass creation)
**File**: `backend/src/api/v1/endpoints/compass.py`
- ADD endpoint: `PATCH /compass/{id}/validate-data` for saving edits
- Current compass creation already works ✅
- Just need save endpoint for manual edits
- **Estimated**: **50 lines of code**

---

## Data Flow: Before vs After

### BEFORE (Current)
```
Step 1: Select household
  ↓
Step 2: AUTO-SYNC
  ├─ Execute Step Functions
  ├─ Process data (hidden from user)
  ├─ Merge into compass
  └─ Emit compass → Go to Step 3
  ↓
Step 3: Edit document
```

**Time in Step 2**: 2-3 seconds (just loading)
**User sees**: Only sync status badges
**User can edit**: ❌ Nothing

### AFTER (New)
```
Step 1: Select household
  ↓
Step 2: VALIDATE DATA
  ├─ Execute Step Functions (background)
  ├─ Process data
  ├─ SHOW DATA IN EDITABLE FORM ← NEW!
  ├─ User reviews all 23 fields
  ├─ User makes corrections
  ├─ User fills missing fields
  ├─ User clicks "Continue"
  └─ Emit compass → Go to Step 3
  ↓
Step 3: Edit document
```

**Time in Step 2**: 1-5 minutes (user review + edits)
**User sees**: All extracted data in table format
**User can edit**: ✅ All 23+ fields

---

## Breaking Changes Assessment

### ✅ NO BREAKING CHANGES to Step 3+

**Why?**
- Step 3 receives the SAME `iCompass` interface
- Just more fields are now populated/validated
- Step 3 document editor works the same way
- Step 4 preview works the same way

### ⚠️ MINOR IMPACT on Navigation

**Current**: Step 2 auto-advances to Step 3
**New**: Step 2 requires user click "Continue"

**Impact**: User now has control over when to proceed (GOOD!)

---

## Estimated Implementation Time

| Task | Time | Priority |
|------|------|----------|
| 1. Update compass.interface.ts | 30 min | HIGH |
| 2. Refactor Step 2 TS component | 2 hrs | HIGH |
| 3. Redesign Step 2 HTML template | 3 hrs | HIGH |
| 4. Style Step 2 SCSS | 1 hr | HIGH |
| 5. Add backend save endpoint | 30 min | MEDIUM |
| 6. Import from notes (AI) | 2 hrs | LOW (Phase 2) |
| 7. Import from previous Compass | 1 hr | LOW (Phase 2) |
| 8. Testing | 1 hr | HIGH |

**Total for Phase 1**: ~7-8 hours
**Total for Phase 2** (with imports): ~10-11 hours

---

## Phased Rollout Recommendation

### Phase 1 (TODAY - Essential for Demo)
✅ Must have:
1. Rename to "Data Validation"
2. Show all 23 fields in editable table
3. Allow manual edits
4. Save button
5. Continue button
6. Data completeness indicator

⏸️ Skip for now:
- Import from meeting notes
- Import from previous Compass
- Advanced validation rules
- Field-level change tracking

### Phase 2 (Next Week)
- Import functionality with AI
- Historical data comparison
- Advanced features

---

## Decision Points

### Questions for You:

1. **Interface Changes**: OK to add new fields to `iCompass` interface? (contactInfo, emergencyContact, etc.)
   - ✅ YES → Proceed with full implementation
   - ❌ NO → Need to discuss alternative structure

2. **All 23 Fields**: Show ALL fields on Step 2, or prioritize subset?
   - Option A: All 23 fields (comprehensive, but long form)
   - Option B: Only required/important fields (~12 fields, faster)

3. **Collapsible Sections**: Group fields into collapsible sections?
   - ✅ YES → Better UX, less overwhelming
   - ❌ NO → Single long form

4. **Phase 1 Scope**: Implement just editable fields first (skip imports)?
   - ✅ YES → Can demo in 7-8 hours
   - ❌ NO → Need full feature set including imports (~11 hours)

5. **Validation Rules**: Enforce required fields or just warnings?
   - Option A: Block "Continue" if required fields empty (strict)
   - Option B: Show warnings but allow proceed (flexible)

---

## Recommended Approach

**My recommendation**:

✅ **Phase 1 (7-8 hours)**:
- All 23 fields visible and editable
- Grouped in collapsible sections (less overwhelming)
- Show warnings for missing important fields
- Allow proceed even if incomplete (flexible)
- Skip import functionality for now

✅ **Phase 2** (add imports when needed):
- Import from meeting notes with AI
- Import from previous Compass
- More advanced validation

This gets you a **working Data Validation step quickly** that satisfies the transcript requirements, then we enhance with imports later.

**Ready to proceed? Which decisions above need your input?**
