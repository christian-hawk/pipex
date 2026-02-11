# Compass API Implementation Roadmap

**Date**: 2026-02-10
**Version**: 2.0
**Purpose**: Define minimal viable API vs complete field coverage based on Excel mapping requirements

---

## Executive Summary

Our Compass API should support **all 150+ fields** from the Excel mapping document, but we'll implement in **3 phases**:

1. **Phase 1 (MVP)**: 50 core fields actively used by Excel export service ✅ **~90% complete**
2. **Phase 2 (Extended)**: 40 additional fields from mapping doc for comprehensive data capture 🟡 **~30% complete**
3. **Phase 3 (Future)**: 60+ fields for advanced features and integrations ⚪ **Not started**

**Current Gap**: API can handle most data via JSONB payload storage, but OpenAPI contract doesn't document all fields. UI only exposes ~60 of 150+ fields.

---

## Architecture Approach

### Strategy: Flexible Schema with Progressive UI

```
┌─────────────────────────────────────────────────────────────┐
│  DATABASE (PostgreSQL JSONB)                                 │
│  • Can store ANY field structure from mapping doc            │
│  • No schema migration needed for new fields                 │
│  • CompassSnapshot.payload = full JSON blob                  │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  API LAYER (FastAPI + Pydantic)                              │
│  • OpenAPI contract defines ALL possible fields              │
│  • Validation optional (all fields optional for flexibility) │
│  • Computed fields service enriches data                     │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  UI LAYER (Angular Progressive)                              │
│  Phase 1: Core fields (Client, Meeting, Income, Estate)     │
│  Phase 2: Extended fields (Advisor, Compliance, Tax)        │
│  Phase 3: Advanced fields (Opportunities, Milestones, etc.) │
└─────────────────────────────────────────────────────────────┘
```

**Key Principle**: API contract should be **complete and permissive**. UI reveals fields **progressively** based on user needs.

---

## Phase 1: Minimal Viable Product (MVP)

### Status: ~90% Complete ✅

**Goal**: Support Excel export generation with core compass functionality

### Core Domains (50 fields)

#### 1. Client Profile (10 fields)
| Field | Type | Status | Data Source | Used In Export |
|-------|------|--------|-------------|----------------|
| `firstName` | string | ✅ Implemented | Redtail | Summary sheet |
| `lastName` | string | ✅ Implemented | Redtail | Summary sheet |
| `email` | string | ❌ **Missing from OpenAPI** | Redtail | Contact info |
| `dateOfBirth` | date | ✅ Implemented | Redtail | Calculations |
| `age` | integer (computed) | ✅ Implemented | Calculated | Demographics |
| `dateOfRetirement` | date | ✅ Implemented | Manual | Calculations |
| `ageAtRetirement` | integer (computed) | ✅ Implemented | Calculated | Planning |
| `isVulnerable` | boolean | ✅ Implemented | Manual/Age-based | Compliance |
| `hasCapacityIssues` | boolean | ✅ Implemented | Manual | Compliance |
| `isTaxSensitive` | boolean | ✅ Implemented | Redtail UDF | Tax planning |

**Missing**:
- `email` field not in OpenAPI Client schema (used by export line 164)

---

#### 2. Meeting Information (12 fields)
| Field | Type | Status | Data Source | Used In Export |
|-------|------|--------|-------------|----------------|
| `meeting.id` | uuid | ✅ Implemented | Auto-generated | Tracking |
| `meeting.date` | date | ✅ Implemented | Outlook/Redtail | Header |
| `meeting.attendees` | array | ⚠️ **Type mismatch** | Outlook | Summary |
| `meeting.preparedBy` | array | ⚠️ **Type mismatch** | Internal workflow | Summary |
| `meeting.reviewedBy` | object | ✅ Implemented | Internal workflow | Compliance |
| `meeting.totalFocusMeetings` | integer | ✅ Implemented | Calculated | Milestones |
| `meeting.wealthCoachingAnniversary` | date | ✅ Implemented | CRM | Milestones |
| `meeting.housekeepingList` | array | ✅ Implemented | Manual | Action items |
| `meeting.teamNotes` | string | ✅ Implemented | Manual | Notes sheet |
| `meeting.nextMeeting.date` | date | ✅ Implemented | Manual | Follow-up |
| `meeting.nextMeeting.topic` | string | ✅ Implemented | Manual | Agenda |
| `meeting.nextMeeting.notes` | string | ✅ Implemented | Manual | Planning |

**Issues**:
- `attendees`/`preparedBy`: OpenAPI defines as array of `{userId, displayName}` objects, but export expects string arrays (lines 134-140 in excel_export_service.py)
- Need to standardize: Keep objects, update export to extract `displayName` values

---

#### 3. Household/Contact (8 fields)
| Field | Type | Status | Data Source | Used In Export |
|-------|------|--------|-------------|----------------|
| `household.id` | uuid | ✅ Implemented | Auto-generated | Tracking |
| `household.contactInfo.phone` | string | ❌ **Missing from OpenAPI** | Redtail | Contact sheet |
| `household.contactInfo.address` | string | ❌ **Missing from OpenAPI** | Redtail | Contact sheet |
| `household.contactInfo.clientSince` | date | ❌ **Missing from OpenAPI** | Redtail | Milestones |
| `household.netWorth.amount` | number | ✅ Implemented | Orion/Manual | Summary |
| `household.netWorth.asOfDate` | date | ✅ Implemented | Orion | Summary |
| `household.riskProfile` | enum | ✅ Implemented | Redtail/Survey | Planning |
| `household.primaryResidenceValue` | number | ✅ Implemented | Redtail/Manual | Net worth |

**Missing**:
- Entire `contactInfo` object not documented in OpenAPI Household schema
- Used extensively in export service (lines 165-167)

---

#### 4. Accounts (12 fields per account)
| Field | Type | Status | Data Source | Used In Export |
|-------|------|--------|-------------|----------------|
| `account.id` | uuid | ✅ Implemented | Orion | Tracking |
| `account.name` | string | ✅ Implemented | Orion | Portfolio sheet |
| `account.balance` | number | ✅ Implemented | Orion | Portfolio sheet |
| `account.accountType` | string | ✅ Implemented | Orion | Portfolio sheet |
| `account.owner` | string | ✅ Implemented | Orion | Portfolio sheet |
| `account.isQualified` | boolean | ✅ Implemented | Orion | Tax calculations |
| `account.custodian` | string | ✅ Implemented | Orion | Portfolio sheet |
| `account.allocation.incomePercent` | number | ✅ Implemented | Manual | Planning |
| `account.allocation.growthPercent` | number | ✅ Implemented | Manual | Planning |
| `account.allocation.reservePercent` | number | ✅ Implemented | Manual | Planning |
| `account.cumulativeDistributions` | number | ✅ Implemented | Orion | Income tracking |
| `account.beneficiariesText` | string | ✅ Implemented | Schwab/Manual | Estate sheet |

**Status**: Fully implemented ✅

---

#### 5. Income Planning (8 fields)
| Field | Type | Status | Data Source | Used In Export |
|-------|------|--------|-------------|----------------|
| `incomeDepartment.currentIncomeYears` | number | ✅ Implemented | Calculated | Income sheet |
| `incomeDepartment.desiredIncomeYears` | number | ✅ Implemented | Manual/Comfort Spectrum | Income sheet |
| `incomeDepartment.withdrawalRate10YearPercentage` | number | ✅ Implemented | Manual | Planning |
| `incomeDepartment.incomeNeedTravel` | number | ✅ Implemented | Manual | Budget |
| `incomeDepartment.lastDiscussedDate` | date | ✅ Implemented | Redtail notes | Tracking |
| `incomeDepartment.explanation` | string | ✅ Implemented | Manual | Notes |
| `incomeDepartment.wealthCoachNotes` | string | ✅ Implemented | Manual | Coach prep |
| `incomeDepartment.comfortSpectrum.isOnFile` | boolean | ✅ Implemented | Manual | Compliance |

**Status**: Fully implemented ✅

---

### Phase 1 Summary

**Completed**: 42/50 fields (84%)
**Missing from OpenAPI**: 8 fields
**Type Issues**: 2 fields (attendees, preparedBy)

**Immediate Actions**:
1. Add `email` to Client schema
2. Add `contactInfo` object to Household schema
3. Fix attendees/preparedBy type documentation

---

## Phase 2: Extended Data Capture

### Status: ~30% Complete 🟡

**Goal**: Support comprehensive data validation and advisor workflow

### Additional Domains (40 fields)

#### 6. Advisor & Workflow Fields (10 fields)
| Field | Type | Current Status | Data Source | Priority |
|-------|------|----------------|-------------|----------|
| `household.maritalStatus` | enum | ✅ Database + UI | Redtail | MEDIUM |
| `household.gender` | enum | ✅ Database + UI | Redtail | MEDIUM |
| `household.referredBy` | string | ✅ Database + UI | Redtail | MEDIUM |
| `household.servicingAdvisor` | string | ✅ Database + UI | Internal | HIGH |
| `household.writingAdvisor` | string | ✅ Database + UI | Internal | HIGH |
| `meeting.meetingType` | enum | ⚠️ Partial | Redtail activity | HIGH |
| `meeting.meetingSeries` | string | ⚠️ Partial | Calculated | LOW |
| `household.category` | string | ❌ Missing | Redtail UDF | MEDIUM |
| `household.tags` | array | ❌ Missing | Redtail tags | LOW |
| `household.servicing.lastReviewDate` | date | ❌ Missing | Redtail | HIGH |
| `household.servicing.nextReviewDate` | date | ❌ Missing | Calculated | HIGH |

**Status**:
- ✅ Advisor fields in database/UI but **NOT in OpenAPI contract**
- ❌ Servicing dates not implemented
- ❌ NOT used by current Excel export

**Decision Needed**: Are these fields actually required?
- Excel mapping doc shows them (rows 70-72, 116-117 in mapping)
- Export service doesn't use them
- **Recommendation**: Keep database fields, add to OpenAPI, skip UI export for now

---

#### 7. Professional Team & Contacts (8 fields)
| Field | Type | Current Status | Data Source | Priority |
|-------|------|----------------|-------------|----------|
| `household.professionalTeam.cpaName` | string | ✅ Frontend only | Manual | MEDIUM |
| `household.professionalTeam.attorneyName` | string | ✅ Frontend only | Manual | MEDIUM |
| `household.professionalTeam.insuranceAgent` | string | ✅ Frontend only | Manual | LOW |
| `household.emergencyContact.name` | string | ✅ Frontend only | Redtail | HIGH |
| `household.emergencyContact.relationship` | string | ✅ Frontend only | Redtail | HIGH |
| `household.emergencyContact.phone` | string | ✅ Frontend only | Redtail | HIGH |
| `household.isEvexiaAccountingClient` | boolean | ✅ Implemented | Redtail UDF | MEDIUM |
| `household.hasPermissionToShareWithAccountant` | boolean | ✅ Implemented | Redtail UDF | MEDIUM |
| `household.permissionToShareDate` | date | ✅ Implemented | Redtail | MEDIUM |
| `household.taxAndAccountingNotes` | string | ✅ Implemented | Manual | LOW |

**Status**: Fields defined in interface but not in OpenAPI or database
**Recommendation**: Add to OpenAPI, create database columns if used

---

#### 8. Estate Planning Extended (10 fields)
| Field | Type | Current Status | Data Source | Priority |
|-------|------|----------------|-------------|----------|
| `estatePlan.hasPlan` | boolean | ✅ Implemented | Manual | HIGH |
| `estatePlan.isManagedByEvexia` | boolean | ✅ Implemented | Internal | MEDIUM |
| `estatePlan.areDocumentsOnFile` | boolean | ✅ Implemented | SharePoint | HIGH |
| `estatePlan.lastBeneficiaryReviewDate` | date | ✅ Implemented | Redtail | HIGH |
| `estatePlan.notes` | string | ✅ Implemented | Manual | LOW |
| `estatePlan.estateDocsLocation` | string | ✅ Implemented | SharePoint | MEDIUM |
| `estatePlan.beneficiariesText` | string | ✅ Implemented | Manual | MEDIUM |
| `estatePlan.powerOfAttorney.hasFinancialPOA` | boolean | ✅ Implemented | Docs | HIGH |
| `estatePlan.powerOfAttorney.financialPOAName` | string | ✅ Implemented | Docs | MEDIUM |
| `estatePlan.powerOfAttorney.hasHealthcarePOA` | boolean | ✅ Implemented | Docs | MEDIUM |
| `estatePlan.powerOfAttorney.healthcarePOAName` | string | ✅ Implemented | Docs | MEDIUM |
| `estatePlan.powerOfAttorney.status` | enum | ✅ Implemented | Docs | HIGH |
| `estatePlan.powerOfAttorney.isOnFileWithEvexia` | boolean | ✅ Implemented | SharePoint | MEDIUM |
| `estatePlan.powerOfAttorney.isOnFileWithCustodian` | boolean | ✅ Implemented | Schwab | MEDIUM |
| `estatePlan.trustedContacts[]` | array | ✅ Implemented | Schwab/Manual | HIGH |

**Status**: Fully implemented in OpenAPI ✅
**Used by export**: Yes, extensively (lines 516-642 in excel_export_service.py)

---

#### 9. Tax & Compliance (12 fields)
| Field | Type | Current Status | Data Source | Priority |
|-------|------|----------------|-------------|----------|
| `account.rmd.year` | integer | ✅ Implemented | Calculated | HIGH |
| `account.rmd.required` | number | ✅ Implemented | Calculated | HIGH |
| `account.rmd.satisfied` | boolean | ✅ Implemented | Manual/Orion | HIGH |
| `account.distributions.monthlyGross` | number | ⚠️ Partial | Orion/Manual | HIGH |
| `account.distributions.monthlyNet` | number | ⚠️ Partial | Calculated | HIGH |
| `account.distributions.federalWithholding` | number | ⚠️ Partial | Manual | HIGH |
| `account.distributions.purpose` | string | ⚠️ Partial | Manual | LOW |
| `calculations.taxPlanning.federalBracket` | string | ❌ Missing | Calculated | MEDIUM |
| `calculations.taxPlanning.stateTax` | string | ❌ Missing | Calculated | MEDIUM |
| `calculations.taxPlanning.currentWithholding` | number | ❌ Missing | Orion | MEDIUM |
| `calculations.taxPlanning.projectedUnderpayment` | number | ❌ Missing | Calculated | MEDIUM |
| `calculations.taxPlanning.recommendation` | string | ❌ Missing | Generated | LOW |

**Status**: RMD implemented, distributions partial, tax planning missing
**Used by export**: Yes (lines 411-514 in excel_export_service.py)

**Recommendation**:
- Add distribution fields to Account schema
- Create tax planning calculation service
- Expose via `/api/v1/compass/{id}/calculations` endpoint

---

### Phase 2 Summary

**Completed**: 12/40 fields (30%)
**In Database but not OpenAPI**: 5 fields (Phase 2 advisor fields)
**In Frontend but not Database**: 6 fields (professional team, emergency contact)
**Completely Missing**: 17 fields (tax calculations, servicing dates, distributions)

**Recommended Priority**:
1. **HIGH**: Add Phase 2 advisor fields to OpenAPI (already in DB)
2. **HIGH**: Implement servicing date tracking
3. **MEDIUM**: Add professional team to database
4. **MEDIUM**: Implement tax planning calculations
5. **LOW**: Add meeting series/category metadata

---

## Phase 3: Advanced Features (Future)

### Status: Not Started ⚪

**Goal**: Support advanced planning, opportunities tracking, and integrations

### Advanced Domains (60+ fields)

#### 10. Income Opportunities (8 fields)
From Excel mapping rows 27-28 and export service lines 382-408

| Field | Type | Data Source | Priority |
|-------|------|-------------|----------|
| `incomeDepartment.opportunities[].type` | enum | Calculated | MEDIUM |
| `incomeDepartment.opportunities[].description` | string | Generated | MEDIUM |
| `incomeDepartment.opportunities[].amount` | number | Calculated | MEDIUM |
| `incomeDepartment.opportunities[].accountId` | uuid | Reference | MEDIUM |
| `calculations.recommendedSweep.amount` | number | Calculated | MEDIUM |
| `calculations.recommendedSweep.from` | string | Calculated | MEDIUM |
| `calculations.recommendedSweep.to` | string | Calculated | MEDIUM |
| `calculations.recommendedSweep.newIncomeYears` | number | Calculated | LOW |

**Note**: These are calculated fields from Compass 1.0 Excel formulas
**Recommendation**: Implement as computed fields service expansion

---

#### 11. Milestones & Tracking (10 fields)
From Excel mapping rows 86-88

| Field | Type | Data Source | Priority |
|-------|------|-------------|----------|
| `meeting.milestones.clientAnniversary` | date | CRM | LOW |
| `meeting.milestones.yearsAsClient` | integer | Calculated | LOW |
| `meeting.milestones.founderProBono` | boolean | CRM | LOW |
| `meeting.milestones.comfortSpectrum` | string | Plan | LOW |
| `meeting.milestones.currentStatus` | string | Workflow | LOW |
| `household.wealthCoachingJourney.currentStep` | string | Monday.com | LOW |
| `household.wealthCoachingJourney.pausedDate` | date | Monday.com | LOW |
| `lastMeetingRecap.whatTheyDid[]` | array | Redtail | MEDIUM |
| `lastMeetingRecap.whatEvexiaDid[]` | array | Redtail | MEDIUM |
| `lastMeetingRecap.documentsRequested[]` | array | Redtail | MEDIUM |

**Status**: Partial (lastMeetingRecap exists in OpenAPI)
**Recommendation**: Low priority, add if workflow tracking needed

---

#### 12. Meeting Agenda & Topics (12+ fields)
From Excel mapping rows 88-99 and export service lines 702-741

| Field | Type | Data Source | Priority |
|-------|------|-------------|----------|
| `meetingAgenda[].topicNumber` | integer | Template | MEDIUM |
| `meetingAgenda[].title` | string | Template/Manual | MEDIUM |
| `meetingAgenda[].notesToWealthCoach` | string | Manual | MEDIUM |
| `meetingAgenda[].teamNotes` | string | Manual | MEDIUM |
| `topics[].title` | string | Template | LOW |
| `topics[].content` | string | Manual | LOW |
| `we_did[]` | array | Meeting notes | MEDIUM |
| `they_did[]` | array | Meeting notes | MEDIUM |
| `next_meeting_actions[]` | array | Meeting notes | MEDIUM |
| `notes` | string | Freeform | LOW |

**Status**: meetingAgenda in OpenAPI, topics/actions missing
**Used by export**: Yes (lines 644-813 in excel_export_service.py)

**Recommendation**: Medium priority for full meeting workflow

---

#### 13. Referenced Documents (6 fields)
From Excel mapping row 59

| Field | Type | Data Source | Priority |
|-------|------|-------------|----------|
| `incomeDepartment.referencedDocuments[].name` | string | SharePoint | LOW |
| `incomeDepartment.referencedDocuments[].uri` | string | SharePoint | LOW |
| `incomeDepartment.referencedDocuments[].type` | string | File type | LOW |
| `incomeDepartment.comfortSpectrum.isInAlignment` | boolean | Calculated | MEDIUM |
| `household.financialGoals` | string | Manual | MEDIUM |
| `household.mortality` | string | Actuarial table | MEDIUM |

**Status**: Defined in OpenAPI, not heavily used
**Recommendation**: Low priority

---

#### 14. Crypto & Alternative Investments (4 fields)
From Excel mapping rows 117-119

| Field | Type | Data Source | Priority |
|-------|------|-------------|----------|
| `household.cryptoOptOut` | boolean | Redtail UDF | LOW |
| `household.cryptoOptOutDate` | date | Redtail | LOW |
| `household.dividendGrowthXAllocation` | number | Policy | LOW |
| `household.alternativeInvestments` | object | Orion | LOW |

**Status**: Not implemented
**Recommendation**: Very low priority, niche feature

---

### Phase 3 Summary

**Total Fields**: ~60
**Implemented**: 5 (meetingAgenda basics)
**Priority**: LOW - These are advanced workflow and calculation features

**Recommendation**: Implement only if specific user requests or workflow requirements emerge

---

## OpenAPI Contract Update Strategy

### Approach: Complete, Permissive Contract

**Philosophy**: Document all fields in OpenAPI, make most optional, validate selectively

### Update Plan

#### 1. Client Schema Enhancement
```yaml
Client:
  type: object
  required:
    - id
    - firstName
    - lastName
    - dateOfBirth
  properties:
    id:
      type: string
      format: uuid
    firstName:
      type: string
    lastName:
      type: string
    email:                          # ADD THIS
      type: string
      format: email
      description: Client email address
    dateOfBirth:
      type: string
      format: date
    dateOfRetirement:
      type: string
      format: date
    age:
      type: integer
      readOnly: true
      description: Calculated from DOB
    ageAtRetirement:
      type: integer
      readOnly: true
      description: Calculated from DOB and retirement date
    isVulnerable:
      type: boolean
      description: Age >= 62 or other vulnerability factors
    hasCapacityIssues:
      type: boolean
    isBeingExploited:
      type: boolean
    vulnerabilityNotes:
      type: string
    isTaxSensitive:
      type: boolean
    maritalStatus:                  # ADD THIS (Phase 2)
      type: string
      enum: [Single, Married, Divorced, Widowed, Separated, Domestic Partnership]
    gender:                         # ADD THIS (Phase 2)
      type: string
      enum: [Male, Female, Non-binary, Prefer not to say]
```

---

#### 2. Household Schema Enhancement
```yaml
Household:
  type: object
  required:
    - id
    - clients
  properties:
    id:
      type: string
      format: uuid
    clients:
      type: array
      items:
        $ref: '#/components/schemas/Client'
      minItems: 1

    # ADD THIS - Contact Information
    contactInfo:
      type: object
      properties:
        phone:
          type: string
        address:
          type: string
        clientSince:
          type: string
          format: date

    # ADD THIS - Emergency Contact
    emergencyContact:
      type: object
      properties:
        name:
          type: string
        relationship:
          type: string
        phone:
          type: string

    # ADD THIS - Professional Team
    professionalTeam:
      type: object
      properties:
        cpaName:
          type: string
        attorneyName:
          type: string
        insuranceAgent:
          type: string

    # ADD THIS - Servicing Information
    servicing:
      type: object
      properties:
        lastReviewDate:
          type: string
          format: date
        nextReviewDate:
          type: string
          format: date

    # ADD THIS - Phase 2 Advisor Fields
    referredBy:
      type: string
      description: Referral source
    servicingAdvisor:
      type: string
      description: Primary servicing advisor
    writingAdvisor:
      type: string
      description: Primary writing advisor

    # ADD THIS - Categorization
    tags:
      type: array
      items:
        type: string
    category:
      type: string

    # Existing fields...
    accounts:
      type: array
      items:
        $ref: '#/components/schemas/Account'
    estatePlan:
      $ref: '#/components/schemas/EstatePlan'
    incomeDepartment:
      $ref: '#/components/schemas/IncomeDepartment'
    netWorth:
      $ref: '#/components/schemas/NetWorth'
    riskProfile:
      type: string
      enum: [conservative, moderate, balanced, growth, aggressive]
    mortality:
      type: string
    primaryResidenceValue:
      type: number
    financialGoals:
      type: string
    isEvexiaAccountingClient:
      type: boolean
    hasPermissionToShareWithAccountant:
      type: boolean
    permissionToShareDate:
      type: string
      format: date
    taxAndAccountingNotes:
      type: string
```

---

#### 3. Account Schema Enhancement
```yaml
Account:
  type: object
  properties:
    # Existing fields...
    id:
      type: string
      format: uuid
    name:
      type: string
    balance:
      type: number
    accountType:
      type: string
    owner:
      type: string
    isQualified:
      type: boolean
    custodian:
      type: string
    allocation:
      $ref: '#/components/schemas/AccountAllocation'
    cumulativeDistributions:
      type: number

    # ADD THIS - Distribution Details
    distributions:
      type: object
      properties:
        monthlyGross:
          type: number
        monthlyNet:
          type: number
        federalWithholding:
          type: number
          description: Percentage (0-100)
        purpose:
          type: string

    # Existing RMD
    rmd:
      type: object
      properties:
        year:
          type: integer
        required:
          type: number
        ytd:
          type: number
          description: Year-to-date distributions
        satisfied:
          type: boolean

    # Existing beneficiaries
    beneficiaries:
      type: array
      items:
        $ref: '#/components/schemas/Beneficiary'
    beneficiariesText:
      type: string

    # ADD THIS - Account notes
    notes:
      type: string
```

---

#### 4. Meeting Schema Enhancement
```yaml
Meeting:
  type: object
  properties:
    id:
      type: string
      format: uuid
    date:
      type: string
      format: date

    # FIX THIS - Standardize attendees
    attendees:
      type: array
      items:
        $ref: '#/components/schemas/TeamMember'
      description: Array of team member objects with userId and displayName

    # FIX THIS - Standardize preparedBy
    preparedBy:
      type: array
      items:
        $ref: '#/components/schemas/TeamMember'
      description: Array of team member objects with userId and displayName

    reviewedBy:
      $ref: '#/components/schemas/TeamMember'

    # ADD THIS - Meeting type
    meetingType:
      type: string
      enum: [investment, wealth_coaching, annual_review, quarterly_review, ad_hoc]

    # ADD THIS - Meeting series
    meetingSeries:
      type: string
      description: e.g., "Q1 2026 Reviews"

    nextMeeting:
      $ref: '#/components/schemas/NextMeeting'
    totalFocusMeetings:
      type: integer
    wealthCoachingAnniversary:
      type: string
      format: date
    housekeepingList:
      type: array
      items:
        $ref: '#/components/schemas/HousekeepingItem'
    teamNotes:
      type: string

    # ADD THIS - Milestones (Phase 3)
    milestones:
      type: object
      properties:
        clientAnniversary:
          type: string
          format: date
        yearsAsClient:
          type: integer
          readOnly: true
        founderProBono:
          type: boolean
        comfortSpectrum:
          type: string
        currentStatus:
          type: string

    # ADD THIS - Meeting agenda (already partially exists)
    agenda:
      type: array
      items:
        type: string
```

---

#### 5. Calculations Schema (NEW)
```yaml
Calculations:
  type: object
  description: Computed fields and calculations
  properties:
    incomeYears:
      type: object
      properties:
        totalIncomeAccounts:
          type: number
        monthlyDistributions:
          type: number
        annualWithdrawals:
          type: number
        incomeYears:
          type: number
        targetRange:
          type: string
        status:
          type: string
        breakdown:
          type: object
          additionalProperties:
            type: number

    recommendedSweep:
      type: object
      properties:
        amount:
          type: number
        from:
          type: string
        to:
          type: string
        purpose:
          type: string
        newBalance:
          type: number
        newIncomeYears:
          type: number

    rmd:
      type: object
      description: RMD calculations by client
      additionalProperties:
        type: object
        properties:
          age:
            type: integer
          factor:
            type: number
          required:
            type: number
          ytd:
            type: number
          satisfied:
            type: boolean

    taxPlanning:
      type: object
      properties:
        federalBracket:
          type: string
        stateTax:
          type: string
        currentWithholding:
          type: number
        projectedUnderpayment:
          type: number
        recommendation:
          type: string
```

---

### Update Schedule

#### Week 1: Phase 1 Completeness
- [ ] Add `email` to Client schema
- [ ] Add `contactInfo` object to Household schema
- [ ] Fix `attendees`/`preparedBy` type documentation
- [ ] Update Household and HouseholdUpdate schemas
- [ ] Regenerate TypeScript types from OpenAPI

#### Week 2: Phase 2 Advisor Fields
- [ ] Add Phase 2 advisor fields to Household schema
  - `maritalStatus`, `gender` to Client
  - `referredBy`, `servicingAdvisor`, `writingAdvisor` to Household
- [ ] Add `emergencyContact` object to Household schema
- [ ] Add `professionalTeam` object to Household schema
- [ ] Add `servicing` object to Household schema
- [ ] Update backend to validate these fields

#### Week 3: Phase 2 Extended
- [ ] Add `distributions` object to Account schema
- [ ] Add `meetingType` and `meetingSeries` to Meeting schema
- [ ] Add `tags` and `category` to Household schema
- [ ] Add `Calculations` component schema
- [ ] Create `/api/v1/compass/{id}/calculations` endpoint

#### Week 4: Testing & Documentation
- [ ] Update API documentation with examples
- [ ] Test all new fields with Excel export service
- [ ] Create Postman/OpenAPI test collection
- [ ] Update frontend TypeScript interfaces to match

---

## Database Schema Approach

### Current Architecture: JSONB Payload Storage

```sql
-- CompassSnapshot table stores full JSON in payload column
CREATE TABLE compass_snapshots (
    report_id UUID PRIMARY KEY,
    meeting_id UUID REFERENCES external_data.meetings(meeting_id),
    payload JSONB NOT NULL,  -- Full compass document
    status VARCHAR(50),
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    finalized_at TIMESTAMP
);
```

**Advantages**:
- ✅ Can store ANY field structure without migrations
- ✅ Flexible schema evolution
- ✅ Full document retrieval is fast
- ✅ Version history is easy (store full snapshots)

**Disadvantages**:
- ❌ Harder to query specific nested fields
- ❌ No database-level validation
- ❌ Indexing nested fields requires GIN indexes

---

### Hybrid Approach (Recommended)

Keep JSONB for flexibility + Add normalized columns for frequently queried fields:

```sql
-- Keep existing structure
CREATE TABLE compass_snapshots (
    report_id UUID PRIMARY KEY,
    meeting_id UUID REFERENCES external_data.meetings(meeting_id),
    household_id UUID REFERENCES external_data.households(household_id),

    -- Add denormalized fields for common queries
    status VARCHAR(50),
    meeting_date DATE,
    servicing_advisor VARCHAR(255),
    writing_advisor VARCHAR(255),

    -- Keep full payload for flexibility
    payload JSONB NOT NULL,

    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    finalized_at TIMESTAMP
);

-- Index for queries
CREATE INDEX idx_compass_meeting_date ON compass_snapshots(meeting_date);
CREATE INDEX idx_compass_servicing ON compass_snapshots(servicing_advisor);
CREATE INDEX idx_compass_household ON compass_snapshots(household_id);

-- GIN index for JSONB queries
CREATE INDEX idx_compass_payload_gin ON compass_snapshots USING GIN(payload);
```

**Query Examples**:
```sql
-- Fast query on indexed columns
SELECT report_id, meeting_date, servicing_advisor
FROM compass_snapshots
WHERE servicing_advisor = 'Sarah Johnson'
  AND meeting_date >= '2026-01-01';

-- Flexible JSONB queries for any field
SELECT report_id, payload->'household'->'clients'->0->>'firstName' as first_name
FROM compass_snapshots
WHERE payload->'household'->>'maritalStatus' = 'Married';
```

---

### Migration Strategy

**NO BREAKING CHANGES NEEDED**

Since we use JSONB payload storage:
1. OpenAPI contract defines ALL possible fields
2. Frontend sends any subset of fields
3. Backend stores everything in `payload` JSONB
4. No database migrations required for new fields

**Only migrate when**:
- Adding indexed columns for query performance
- Adding foreign key relationships
- Adding database-level constraints

**Example: Adding Phase 2 fields** (already done):
```sql
-- Optional: Denormalize to households table for queries
ALTER TABLE external_data.households
  ADD COLUMN marital_status VARCHAR(50),
  ADD COLUMN gender VARCHAR(50),
  ADD COLUMN referred_by VARCHAR(255),
  ADD COLUMN servicing_advisor VARCHAR(255),
  ADD COLUMN writing_advisor VARCHAR(255);

-- But ALSO stored in compass_snapshots.payload JSONB
-- This gives us both queryability AND flexibility
```

---

## UI Implementation Strategy

### Progressive Disclosure Approach

**Principle**: Show fields when users need them, not all at once

### Step 2: Data Validation UI (Current)

#### Completed Sections ✅
1. **Basic Information** (10 fields)
   - Client 1/2 name, DOB, age, retirement date
   - ✅ Fully implemented

2. **Important Contacts** (6 fields)
   - Phone, email, address
   - ✅ Fully implemented

3. **Demographics & Advisors** (5 fields) - Phase 2
   - Marital status, gender, referred by, servicing/writing advisor
   - ✅ Added in recent session

#### Recommended Additions (Phase 2 Extended)

4. **Professional Team** (NEW - LOW PRIORITY)
   ```html
   <div class="validation-section">
     <h3>Professional Team</h3>
     <div class="field-grid">
       <div class="form-field">
         <label>CPA/Accountant</label>
         <input type="text" [(ngModel)]="compassData.household.professionalTeam.cpaName">
       </div>
       <div class="form-field">
         <label>Attorney</label>
         <input type="text" [(ngModel)]="compassData.household.professionalTeam.attorneyName">
       </div>
       <div class="form-field">
         <label>Insurance Agent</label>
         <input type="text" [(ngModel)]="compassData.household.professionalTeam.insuranceAgent">
       </div>
     </div>
   </div>
   ```

5. **Emergency Contact** (NEW - MEDIUM PRIORITY)
   ```html
   <div class="validation-section">
     <h3>Emergency Contact</h3>
     <div class="field-grid">
       <div class="form-field">
         <label>Name</label>
         <input type="text" [(ngModel)]="compassData.household.emergencyContact.name">
       </div>
       <div class="form-field">
         <label>Relationship</label>
         <input type="text" [(ngModel)]="compassData.household.emergencyContact.relationship">
       </div>
       <div class="form-field">
         <label>Phone</label>
         <input type="tel" [(ngModel)]="compassData.household.emergencyContact.phone">
       </div>
     </div>
   </div>
   ```

6. **Review Schedule** (NEW - HIGH PRIORITY)
   ```html
   <div class="validation-section">
     <h3>Review Schedule</h3>
     <div class="field-grid">
       <div class="form-field">
         <label>Last Review Date</label>
         <input type="date" [(ngModel)]="compassData.household.servicing.lastReviewDate">
       </div>
       <div class="form-field">
         <label>Next Review Date</label>
         <input type="date" [(ngModel)]="compassData.household.servicing.nextReviewDate">
       </div>
     </div>
   </div>
   ```

---

### Step 3: Income Planning UI

**Current**: Basic income department fields
**Recommended Additions**:

```typescript
// Add distribution tracking per account
<div class="account-distributions" *ngFor="let account of compassData.household.accounts">
  <h4>{{account.name}} - Distributions</h4>

  <div class="form-field">
    <label>Monthly Gross Distribution</label>
    <input type="number" [(ngModel)]="account.distributions.monthlyGross"
           (ngModelChange)="calculateMonthlyNet(account)">
  </div>

  <div class="form-field">
    <label>Federal Withholding %</label>
    <input type="number" [(ngModel)]="account.distributions.federalWithholding"
           (ngModelChange)="calculateMonthlyNet(account)">
  </div>

  <div class="form-field">
    <label>Monthly Net (calculated)</label>
    <input type="number" [(ngModel)]="account.distributions.monthlyNet" readonly>
  </div>

  <div class="form-field">
    <label>Purpose</label>
    <input type="text" [(ngModel)]="account.distributions.purpose">
  </div>
</div>
```

---

### Step 4: Estate Planning UI

**Current**: Good coverage
**Recommended**: Add trusted contacts management

```html
<div class="trusted-contacts-section">
  <h3>Trusted Contacts</h3>
  <button (click)="addTrustedContact()">+ Add Trusted Contact</button>

  <div class="trusted-contact-card" *ngFor="let contact of compassData.household.estatePlan.trustedContacts; let i = index">
    <div class="form-field">
      <label>Name</label>
      <input type="text" [(ngModel)]="contact.name">
    </div>
    <div class="form-field">
      <label>Relationship</label>
      <input type="text" [(ngModel)]="contact.relationship">
    </div>
    <div class="form-field">
      <label>Phone</label>
      <input type="tel" [(ngModel)]="contact.phone">
    </div>
    <div class="form-field">
      <label>In Schwab?</label>
      <input type="checkbox" [(ngModel)]="contact.isInSchwab">
    </div>
    <button class="remove-btn" (click)="removeTrustedContact(i)">Remove</button>
  </div>
</div>
```

---

### Step 5: Meeting Notes UI (Future - Phase 3)

```html
<div class="meeting-notes-section">
  <h3>Meeting Agenda</h3>

  <div class="agenda-topic" *ngFor="let topic of compassData.meetingAgenda; let i = index">
    <h4>Topic {{topic.topicNumber}}: {{topic.title}}</h4>

    <div class="form-field">
      <label>Notes to Wealth Coach</label>
      <textarea [(ngModel)]="topic.notesToWealthCoach" rows="3"></textarea>
    </div>

    <div class="form-field">
      <label>Team Notes</label>
      <textarea [(ngModel)]="topic.teamNotes" rows="3"></textarea>
    </div>
  </div>

  <h3>Action Items</h3>

  <div class="form-field">
    <label>What We Did</label>
    <textarea [(ngModel)]="compassData.lastMeetingRecap.whatEvexiaDid" rows="4"></textarea>
  </div>

  <div class="form-field">
    <label>What They Did</label>
    <textarea [(ngModel)]="compassData.lastMeetingRecap.whatTheyDid" rows="4"></textarea>
  </div>

  <div class="form-field">
    <label>Documents Requested</label>
    <textarea [(ngModel)]="compassData.lastMeetingRecap.documentsRequested" rows="3"></textarea>
  </div>
</div>
```

---

## Excel Export Service Updates

### Current Usage Analysis

**Fields Actually Used by Export** (from gcp-demo):
- ✅ Client: firstName, lastName, email, age
- ✅ Meeting: date, attendees, preparedBy
- ✅ Household: contactInfo.phone, accounts[], estatePlan, incomeDepartment, netWorth, riskProfile
- ✅ Accounts: name, balance, accountType, owner, isQualified, custodian, distributions, rmd
- ✅ Estate: POA, trusted contacts, beneficiaries
- ✅ Calculations: incomeYears, recommendedSweep, rmd, taxPlanning

**Fields NOT Used by Export**:
- ❌ Phase 2 advisor fields (maritalStatus, gender, referredBy, servicingAdvisor, writingAdvisor)
- ❌ Professional team
- ❌ Tags, category
- ❌ Meeting series/type
- ❌ Milestones

---

### Export Service Enhancement Plan

#### Option 1: Keep Current Export (Recommended)
- Export only fields currently used (~50 core fields)
- Store all fields in database for future use
- Add new sheets/sections as needed

#### Option 2: Expand Export
Add new worksheets for Phase 2+ data:

**New Worksheet: "Advisor Information"**
```python
def _create_advisor_sheet(self, data: Dict[str, Any]):
    """Create advisor and workflow information sheet."""
    ws = self.workbook.create_sheet("Advisor Information")

    household = self._get_household(data)
    meeting = self._get_meeting(data)

    # Servicing Information
    row = 3
    ws[f'A{row}'] = "SERVICING INFORMATION"

    row += 1
    ws[f'A{row}'] = "Servicing Advisor:"
    ws[f'B{row}'] = household.get('servicingAdvisor', 'N/A')

    row += 1
    ws[f'A{row}'] = "Writing Advisor:"
    ws[f'B{row}'] = household.get('writingAdvisor', 'N/A')

    row += 1
    ws[f'A{row}'] = "Referred By:"
    ws[f'B{row}'] = household.get('referredBy', 'N/A')

    # Review Schedule
    row += 2
    ws[f'A{row}'] = "REVIEW SCHEDULE"

    servicing = household.get('servicing', {})
    row += 1
    ws[f'A{row}'] = "Last Review:"
    ws[f'B{row}'] = servicing.get('lastReviewDate', 'N/A')

    row += 1
    ws[f'A{row}'] = "Next Review:"
    ws[f'B{row}'] = servicing.get('nextReviewDate', 'N/A')
```

**New Worksheet: "Professional Team"**
```python
def _create_professional_team_sheet(self, data: Dict[str, Any]):
    """Create professional team contacts sheet."""
    ws = self.workbook.create_sheet("Professional Team")

    household = self._get_household(data)
    professional_team = household.get('professionalTeam', {})

    row = 3
    ws[f'A{row}'] = "PROFESSIONAL TEAM CONTACTS"

    team_items = [
        ('CPA/Accountant', professional_team.get('cpaName', 'N/A')),
        ('Attorney', professional_team.get('attorneyName', 'N/A')),
        ('Insurance Agent', professional_team.get('insuranceAgent', 'N/A')),
    ]

    row += 1
    for name, value in team_items:
        ws.cell(row=row, column=1, value=name)
        ws.cell(row=row, column=2, value=value)
        row += 1
```

**Recommendation**: Start with Option 1, add Option 2 worksheets only if users request

---

## Testing Strategy

### Unit Tests (Backend)

```python
# tests/api/test_compass_phase2_fields.py

def test_compass_create_with_phase2_fields():
    """Test creating compass with Phase 2 advisor fields."""
    payload = {
        "activityId": "108722",
        "household": {
            "maritalStatus": "Married",
            "gender": "Male",
            "referredBy": "John Smith",
            "servicingAdvisor": "Sarah Johnson",
            "writingAdvisor": "Mike Chen"
        }
    }

    response = client.post("/api/v1/compass", json=payload)
    assert response.status_code == 201
    data = response.json()

    assert data["household"]["maritalStatus"] == "Married"
    assert data["household"]["servicingAdvisor"] == "Sarah Johnson"

def test_compass_contact_info_fields():
    """Test contact information fields."""
    payload = {
        "activityId": "108722",
        "household": {
            "contactInfo": {
                "phone": "+1-555-1234",
                "address": "123 Main St, City, ST 12345",
                "clientSince": "2020-01-15"
            }
        }
    }

    response = client.post("/api/v1/compass", json=payload)
    assert response.status_code == 201
    data = response.json()

    assert data["household"]["contactInfo"]["phone"] == "+1-555-1234"
    assert data["household"]["contactInfo"]["clientSince"] == "2020-01-15"

def test_compass_patch_phase2_fields():
    """Test updating Phase 2 fields via PATCH."""
    # Create compass first
    create_response = client.post("/api/v1/compass", json={"activityId": "108722"})
    compass_id = create_response.json()["id"]

    # Update Phase 2 fields
    patch_payload = {
        "household": {
            "servicingAdvisor": "Updated Advisor",
            "contactInfo": {
                "phone": "+1-555-9999"
            }
        }
    }

    response = client.patch(f"/api/v1/compass/{compass_id}", json=patch_payload)
    assert response.status_code == 200

    # Verify update
    get_response = client.get(f"/api/v1/compass/{compass_id}")
    data = get_response.json()

    assert data["household"]["servicingAdvisor"] == "Updated Advisor"
    assert data["household"]["contactInfo"]["phone"] == "+1-555-9999"
```

---

### Integration Tests (Excel Export)

```python
# tests/services/test_excel_export_phase2.py

def test_excel_export_includes_contact_info():
    """Test that Excel export uses contactInfo fields."""
    compass_data = {
        "household": {
            "clients": [{"firstName": "John", "lastName": "Doe", "email": "john@example.com"}],
            "contactInfo": {
                "phone": "+1-555-1234",
                "address": "123 Main St"
            }
        },
        "meeting": {"date": "2026-02-10"}
    }

    excel_bytes = excel_export_service.generate_compass_excel(compass_data)

    # Load workbook and verify
    wb = openpyxl.load_workbook(io.BytesIO(excel_bytes))
    summary_sheet = wb["Executive Summary"]

    # Phone should be in summary sheet
    phone_found = False
    for row in summary_sheet.iter_rows():
        for cell in row:
            if cell.value == "+1-555-1234":
                phone_found = True
                break

    assert phone_found, "Phone number not found in Excel export"

def test_excel_export_handles_missing_phase2_fields():
    """Test Excel export gracefully handles missing Phase 2 fields."""
    compass_data = {
        "household": {
            "clients": [{"firstName": "John", "lastName": "Doe"}],
            # No servicingAdvisor or contactInfo
        },
        "meeting": {"date": "2026-02-10"}
    }

    # Should not crash
    excel_bytes = excel_export_service.generate_compass_excel(compass_data)
    assert excel_bytes is not None
    assert len(excel_bytes) > 0
```

---

### E2E Tests (Frontend)

```typescript
// e2e/compass-phase2-fields.spec.ts

describe('Compass Phase 2 Fields', () => {
  it('should save Phase 2 advisor fields', () => {
    cy.visit('/app/compass/new?activityId=108722');

    // Navigate to Step 2
    cy.get('[data-testid="step-2-tab"]').click();

    // Expand Demographics section
    cy.get('[data-testid="demographics-section"]').click();

    // Fill Phase 2 fields
    cy.get('select[name="maritalStatus"]').select('Married');
    cy.get('select[name="gender"]').select('Male');
    cy.get('input[name="referredBy"]').type('John Smith');
    cy.get('input[name="servicingAdvisor"]').type('Sarah Johnson');
    cy.get('input[name="writingAdvisor"]').type('Mike Chen');

    // Wait for auto-save
    cy.wait(1000);

    // Verify saved by reloading
    cy.reload();

    cy.get('select[name="maritalStatus"]').should('have.value', 'Married');
    cy.get('input[name="servicingAdvisor"]').should('have.value', 'Sarah Johnson');
  });

  it('should display contact info fields', () => {
    cy.visit('/app/compass/new?activityId=108722');
    cy.get('[data-testid="step-2-tab"]').click();

    // Important Contacts section should exist
    cy.get('[data-testid="contacts-section"]').should('exist');
    cy.get('input[name="phone"]').should('exist');
    cy.get('input[name="address"]').should('exist');
  });
});
```

---

## Implementation Checklist

### Phase 1 Completion (HIGH PRIORITY - This Week)

**OpenAPI Contract Updates**:
- [ ] Add `email` field to Client schema
- [ ] Add `contactInfo` object to Household schema
  - [ ] `phone`, `address`, `clientSince` properties
- [ ] Fix `attendees`/`preparedBy` documentation to match implementation
- [ ] Add `emergencyContact` object to Household schema
- [ ] Update HouseholdUpdate schema with same fields

**Backend Updates**:
- [ ] Update Pydantic models to include new fields
- [ ] Add validation for email format
- [ ] Update `build_compass_response()` to include contactInfo
- [ ] Write unit tests for new fields

**Frontend Updates**:
- [ ] Regenerate TypeScript interfaces from OpenAPI
- [ ] Verify Step 2 UI bindings match new interface
- [ ] Update auto-save to handle contactInfo

**Testing**:
- [ ] Test Excel export with contactInfo fields
- [ ] Test PATCH with new fields
- [ ] E2E test for Step 2 form completion

---

### Phase 2 Extended (MEDIUM PRIORITY - Next 2 Weeks)

**OpenAPI Contract**:
- [ ] Add Phase 2 advisor fields to schemas
  - [ ] `maritalStatus`, `gender` to Client
  - [ ] `referredBy`, `servicingAdvisor`, `writingAdvisor` to Household
- [ ] Add `professionalTeam` object to Household
- [ ] Add `servicing` object to Household
- [ ] Add `distributions` object to Account schema
- [ ] Add `meetingType` enum to Meeting schema
- [ ] Add `tags` and `category` to Household

**Database**:
- [ ] Verify Phase 2 migration applied (already done)
- [ ] Add indexes for servicing_advisor, writing_advisor
- [ ] Add professional_team JSONB column to households table (or rely on payload)

**Backend**:
- [ ] Update computed_fields_service to use servicing dates
- [ ] Add validation for Phase 2 enums (maritalStatus, gender)
- [ ] Update Excel export to optionally include Phase 2 worksheets

**Frontend**:
- [ ] Add "Professional Team" section to Step 2 (optional)
- [ ] Add "Review Schedule" section to Step 2 (recommended)
- [ ] Add distribution tracking to account forms (Step 3)

**Testing**:
- [ ] Unit tests for Phase 2 validation
- [ ] Integration tests for all new fields
- [ ] Update Excel export tests

---

### Phase 3 Advanced (LOW PRIORITY - Future)

**OpenAPI Contract**:
- [ ] Add `Calculations` component schema
- [ ] Add `milestones` object to Meeting
- [ ] Add `topics[]` and action items to Compass
- [ ] Add opportunity tracking fields

**Backend**:
- [ ] Create `/api/v1/compass/{id}/calculations` endpoint
- [ ] Implement tax planning calculation service
- [ ] Add income opportunity calculations
- [ ] Add milestone tracking

**Frontend**:
- [ ] Create Step 5 for meeting notes/agenda
- [ ] Add calculations display to income planning
- [ ] Add opportunity recommendations UI
- [ ] Add milestones timeline view

**Export**:
- [ ] Add "Calculations" worksheet
- [ ] Add "Milestones" worksheet
- [ ] Add "Meeting Agenda" worksheet with topics

---

## Field Deprecation Strategy

### Fields to Consider Removing

Based on mapping analysis, these fields are **not used** by export service and **not in Excel mapping requirements**:

1. **`household.tags`** - Not in mapping, not used
2. **`household.category`** - Not in mapping, not used
3. **`meeting.meetingSeries`** - Not in mapping, computed value

**Recommendation**:
- Don't remove yet - keep in OpenAPI as optional
- Mark as `deprecated: true` in OpenAPI
- Remove from UI if not actively used
- Can fully remove in v3.0 if confirmed unused

### Fields to Keep (Even if Not Currently Used)

These are in Excel mapping but not yet used by export - keep for future:

1. **Phase 2 advisor fields** - In mapping rows 70-72
2. **Professional team** - In mapping rows 81-82
3. **Servicing dates** - In mapping row 116-117
4. **Distribution details** - In mapping rows 283-292

---

## Success Metrics

### Phase 1 Success Criteria
- ✅ All 50 core fields documented in OpenAPI
- ✅ Excel export generates without errors
- ✅ No type mismatches between OpenAPI and implementation
- ✅ 100% of export service fields covered in contract

### Phase 2 Success Criteria
- ✅ Phase 2 advisor fields fully integrated (DB → API → UI → Export)
- ✅ Contact info fields working end-to-end
- ✅ Professional team and servicing dates in OpenAPI
- ✅ 80% of Excel mapping fields supported by API

### Phase 3 Success Criteria
- ✅ Calculations endpoint returning tax/RMD/income data
- ✅ Meeting agenda and action items tracking
- ✅ 100% of Excel mapping fields supported (all 150+)
- ✅ Export service includes all Phase 3 worksheets

---

## Conclusion

### Current State Summary

**Strengths**:
- ✅ Core compass functionality working well (~50 fields)
- ✅ JSONB storage provides schema flexibility
- ✅ Excel export service is stable and tested
- ✅ OpenAPI contract exists for most core features

**Gaps**:
- ⚠️ ~20% of fields missing from OpenAPI contract
- ⚠️ Phase 2 fields in database but not documented
- ⚠️ Type mismatches (attendees/preparedBy)
- ⚠️ ~100 fields from mapping doc not yet implemented

**Recommendation**:
1. **This week**: Fix Phase 1 gaps (email, contactInfo, type fixes)
2. **Next 2 weeks**: Complete Phase 2 (advisor fields, professional team, servicing)
3. **Future**: Phase 3 only if business requirements emerge

### API Design Philosophy

**Build for flexibility, reveal progressively**:
- API contract should document ALL 150+ possible fields
- Make fields optional (permissive validation)
- UI reveals fields in phases based on user workflows
- Database stores everything in JSONB (no migrations for new fields)

This approach allows:
- ✅ Rapid feature iteration
- ✅ No breaking changes to API
- ✅ UI can grow without backend changes
- ✅ Export service can add new worksheets anytime

---

**Next Steps**:
1. Review and approve this roadmap
2. Prioritize Phase 1 vs Phase 2 fields
3. Decide on Phase 2 advisor fields (keep or remove?)
4. Begin OpenAPI contract updates this week
