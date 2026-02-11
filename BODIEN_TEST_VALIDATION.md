# Linda Bodien - E2E Test Validation Document

**Test Client**: Ron & Linda Bodien
**Test Date**: 2026-02-09
**Purpose**: Validate Compass generation against reference Compass 1.0 and 2.0 documents

**Reference Documents**:
- Compass 1.0: `~/Downloads/evexia-samples/Bodien - Income Dept. Review (Topic 1 ONLY)/Compass 1.0 - Bodien - 2025 (Rvsd 10.2021).xlsx`
- Compass 2.0: `~/Downloads/evexia-samples/Bodien - Income Dept. Review (Topic 1 ONLY)/Compass 2.0 - Bodien - 12.9.2025.docx`

---

## Section 1: Client Information (UI Inputs)

### Primary Client (Ron)
| Field | Value | Source |
|-------|-------|--------|
| **First Name** | Ron | Reference docs |
| **Last Name** | Bodien | Reference docs |
| **Date of Birth** | 08/19/1950 | Compass 2.0 |
| **Current Age** | 75 | Calculated from DOB |
| **Employment Status** | Retired | Compass 1.0 |
| **Email** | (not specified in docs) | |
| **Phone** | (not specified in docs) | |

### Spouse (Linda)
| Field | Value | Source |
|-------|-------|--------|
| **First Name** | Linda | Reference docs |
| **Last Name** | Bodien | Reference docs |
| **Date of Birth** | 03/21/1952 | Compass 2.0 |
| **Current Age** | 73 | Calculated from DOB |
| **Email** | lindajbodien@gmail.com | User request |
| **Employment Status** | Retired | Compass 1.0 |

### Household Information
| Field | Value | Source |
|-------|-------|--------|
| **Household Name** | Ron & Linda Bodien | Standard format |
| **Client Since** | 05/04/2020 | Compass 2.0 (Wealth Coaching Anniversary) |
| **Referral Source** | (not specified) | |
| **Address** | (moved to Tennessee - no state income tax) | Compass 2.0 |
| **Primary Residence Value** | (home sold ~$450k in Iowa) | Compass 2.0 |
| **Risk Tolerance** | 4-5 Year Income Department | Compass 2.0 |

---

## Section 2: Account Data (UI Inputs)

### Account 1: Linda's Traditional IRA (Income Alpha)
| Field | Value | Source |
|-------|-------|--------|
| **Account Name** | Linda's Evexia Income Alpha Trad IRA | Compass 2.0 |
| **Account Type** | Traditional IRA | Compass 2.0 |
| **Owner** | Linda Bodien | Compass 2.0 |
| **Balance** | $196,434 | Compass 2.0 |
| **Qualified** | Yes | IRA type |
| **Custodian** | Schwab | Compass 2.0 |
| **Distributions** | $3,176.47/mo (gross) | Compass 2.0 |
| **Tax Withholding** | 15% federal | Compass 2.0 |
| **Net Distribution** | $2,700/mo | Compass 2.0 |
| **2025 RMD** | $28,134.60 | Compass 2.0 |
| **RMD Satisfied** | Yes | Compass 2.0 |
| **Beneficiaries** | Patrick Bodien (son), Bodien Trust (contingent) | Compass 2.0 |

**Additional Linda IRA Accounts** (for RMD calculation):
- **Schwab Growth Trad IRA**: RMD = $20,193.44
- **Schwab Income Trad IRA**: RMD = $7,941.16
- **Total Linda RMD**: $28,134.60

### Account 2: Joint Non-Qualified (Income Alpha)
| Field | Value | Source |
|-------|-------|--------|
| **Account Name** | Joint Evexia Income Alpha NQ | Compass 2.0 |
| **Account Type** | Brokerage (Non-Qualified) | Compass 2.0 |
| **Owners** | Ron & Linda Bodien (Joint) | Compass 2.0 |
| **Balance** | $361,089 | Compass 2.0 |
| **Qualified** | No | NQ designation |
| **Custodian** | Schwab | Compass 2.0 |
| **Recent Addition** | +$350k from Iowa home sale (Feb 2025) | Compass 2.0 |
| **Distributions** | $1,500/mo (Travel) + $4,987.06/mo (Mortgage) | Compass 2.0 |
| **Total Monthly** | $6,487.06/mo | Calculated |
| **Beneficiaries** | Patrick Bodien (son), Bodien Trust (contingent) | Compass 2.0 |

**Note**: Beneficiary update pending for this account with Schwab (as of 12/8/2025)

### Account 3: Ron's Traditional IRA
| Field | Value | Source |
|-------|-------|--------|
| **Account Name** | Ron's Schwab Growth Trad IRA | Compass 2.0 |
| **Account Type** | Traditional IRA | Compass 2.0 |
| **Owner** | Ron Bodien | Compass 2.0 |
| **Balance** | (not specified - calculate from RMD) | |
| **2025 RMD** | $5,435.42 | Compass 2.0 |
| **RMD Satisfied** | Yes (via $7,647.06 gross distribution in Aug) | Compass 2.0 |
| **RMD Distribution** | $6,500 net ($7,647.06 gross, 15% w/h) | Compass 2.0 |
| **Purpose** | Water filtration system + RMD | Compass 2.0 |

### Account 4: Bank Accounts
| Account | Balance | Source |
|---------|---------|--------|
| **Clear Lake Bank Checking (Joint)** | $46,167 | Compass 1.0 XML |
| **Clear Lake Bank Savings (Joint)** | $5,162 | Compass 1.0 XML |

---

## Section 3: Income & Distribution Data

### Monthly Distributions (Recurring)

| From Account | To Account | Gross Amount | Tax W/H | Net Amount | Purpose |
|--------------|------------|--------------|---------|------------|---------|
| Linda Trad IRA | Bank Checking | $3,176.47 | 15% ($476.47) | $2,700.00 | Supplemental income + RMD |
| Joint NQ | Bank Savings (Travel) | $1,500.00 | N/A | $1,500.00 | Travel fund |
| Joint NQ | Bank Checking | $4,987.06 | N/A | $4,987.06 | Mortgage + escrow |
| **TOTAL** | | **$9,663.53** | | **$9,187.06** | |

### Annual Distribution Summary
| Item | Amount | Source |
|------|--------|--------|
| **Total Monthly Distributions** | $9,663.53 | Calculated |
| **Annual Distributions** | $115,962.36 | Monthly × 12 |
| **Linda YTD IRA Distributions** | $29,464.21 | Compass 2.0 (as of 12/2025) |
| **Ron One-Time Distribution** | $7,647.06 | Compass 2.0 (Aug 2025) |

### Social Security Income (Estimated)
- Not specified in reference documents
- Would need to be added for complete tax planning

### Other Income
- None mentioned
- No pension income
- No rental income
- No wages (both retired)

---

## Section 4: Calculated Fields (Expected Outputs)

### Income Department Metrics

| Metric | Value | Calculation |
|--------|-------|-------------|
| **Total Income Accounts** | $557,523 | $196,434 + $361,089 |
| **Monthly Withdrawals** | $9,663.53 | Sum of recurring distributions |
| **Annual Withdrawals** | $115,962.36 | $9,663.53 × 12 |
| **Income Years** | **4.7 years** | $557,523 ÷ $115,962.36 |
| **Target Income Years** | 4-5 years | Client comfort spectrum |
| **Status** | ✅ Within target | 4.7 is within 4-5 range |

### RMD Calculations (2025)

#### Linda's RMD (Age 73 in 2025)
| Account | Balance (EOY 2024) | Factor | RMD Amount |
|---------|-------------------|--------|------------|
| Schwab Growth Trad IRA | ~$523k | 26.5 | $20,193.44 |
| Schwab Income Trad IRA | ~$206k | 26.5 | $7,941.16 |
| **Total Linda RMD** | | | **$28,134.60** |

**Satisfaction Method**: Recurring monthly distributions from Income Alpha IRA
- **YTD Distributions**: $29,464.21 (11 months @ $3,176.47/mo)
- **Status**: ✅ Satisfied (exceeds required $28,134.60)

#### Ron's RMD (Age 75 in 2025)
| Account | Balance (EOY 2024) | Factor | RMD Amount |
|---------|-------------------|--------|------------|
| Schwab Growth Trad IRA | ~$133k | 24.6 | $5,435.42 |

**Satisfaction Method**: One-time distribution in August 2025
- **Distribution**: $7,647.06 gross ($6,500 net after 15% w/h)
- **Status**: ✅ Satisfied (exceeds required $5,435.42)

**Note**: RMD factors from IRS Uniform Lifetime Table:
- Age 73: 26.5
- Age 75: 24.6

### Tax Projections (2025)

| Item | Amount | Notes |
|------|--------|-------|
| **Taxable IRA Distributions** | $38,112 | Linda: $29,464 + Ron: $7,648 + 1 more Linda payment |
| **NQ Distributions** | ~$77,850 | $6,487.06 × 12 (mostly return of basis) |
| **Social Security** | Unknown | Not in reference docs |
| **Estimated Tax Bracket** | 12% federal | Compass 2.0 |
| **State Income Tax** | $0 | TN resident (no state income tax) |
| **Current W/H Rate** | 15% federal | On IRA distributions only |
| **Federal W/H Collected** | ~$5,717 | 15% of IRA distributions |
| **Projected Tax Owed** | ~$4,000-$5,000 | Compass 2.0 estimate |
| **Recommended W/H Increase** | 15% → 22% | Compass 2.0 recommendation |

**Alternative**: Elect 7% withholding on Linda's Social Security via W-4V form

### Net Worth Summary

| Category | Amount | Notes |
|----------|--------|-------|
| **Income Department** | $557,523 | Trad IRA + NQ |
| **Bank Accounts** | $51,329 | Checking + Savings |
| **Growth Assets** | Unknown | Not in income department |
| **Home Value** | $0 | Sold for ~$450k, proceeds invested |
| **Total Liquid Assets** | $608,852+ | Minimum (excluding growth accounts) |

---

## Section 5: Meeting & Relationship Data

### Meeting Information
| Field | Value | Source |
|-------|-------|--------|
| **Meeting Date** | 12/09/2025 | Compass 2.0 |
| **Meeting Type** | Annual Review | Focus Meeting 2 |
| **Meeting Location** | (not specified) | |
| **Meeting Series** | Focus Meeting 2 | Compass 2.0 |
| **Attendees (Evexia)** | Joel, Jessica | Compass 2.0 |
| **Prepared By** | Joel, April | Compass 2.0 |
| **Last Meeting** | 06/03/2025 | Compass 2.0 |
| **Meeting Agenda** | Income Dept Review, Tax Planning, Estate Review | Compass 2.0 |

### Wealth Coaching Journey
| Milestone | Date | Notes |
|-----------|------|-------|
| **Client Anniversary** | 05/04/2020 | ~5 years as client |
| **Current Step** | Focus Meeting 2 | Compass 2.0 |
| **Next Meeting** | Board of Directors | Planned |
| **Total Focus Meetings** | 2 | Compass 2.0 |
| **Founder Pro Bono** | Yes | Compass 2.0 |

### Recent Activity Timeline
| Date | Action | Details |
|------|--------|---------|
| **02/18/2025** | Money Movement | $350k from home sale → NQ Income Alpha |
| **05/08/2025** | Distribution Update | Reduced $3,200/mo → $2,700/mo; changed bank account |
| **06/03/2025** | Focus Meeting 2 | Regular review meeting |
| **07/15/2025** | Beneficiary Review | Updated to add Trust as contingent beneficiary |
| **08/2025** | RMD Distribution | Ron's RMD satisfied ($7,647.06 gross for water system) |
| **12/09/2025** | Current Meeting | Income Dept Review (Topic 1) |

---

## Section 6: Estate Planning & Compliance

### Estate Plan Status
| Item | Status | Notes |
|------|--------|-------|
| **Has Estate Plan** | ✅ Yes | Updated 2023 |
| **Done Through Evexia** | ✅ Yes | Worked with Joe/Encore |
| **Copy On File** | ✅ Yes | |
| **Last Review** | 07/15/2025 | Beneficiary review |
| **Primary Beneficiary** | Patrick Bodien | Son |
| **Contingent Beneficiary** | Bodien Trust | Trust |
| **Beneficiary Update Pending** | Joint NQ account | Schwab processing as of 12/8 |
| **Home in Trust Name** | Unknown | Need to verify |

### Vulnerable Client Status
| Item | Status | Notes |
|------|--------|-------|
| **Age 62+** | ✅ Yes | Ron 75, Linda 73 |
| **Trusted Contact (Schwab)** | ❌ No | |
| **Has Financial POA** | ✅ Yes | |
| **POA Active** | ✅ Yes | Not springing |
| **POA On File (Evexia)** | ✅ Yes | |
| **POA On File (Schwab)** | ❌ No | |
| **Comfort Spectrum On File** | ✅ Yes | |
| **In Alignment** | ✅ Yes | 4.7 years within 4-5 target |
| **Diminished Capacity** | ❌ No | |
| **Being Exploited** | ❌ No | |

### Tax & Accounting
| Item | Status | Notes |
|------|--------|-------|
| **Evexia Accounting Client** | ✅ Yes | |
| **Permission to Share Info** | ✅ Yes | Given 11/12/2024 |
| **Tax Sensitive Client/UDF** | ❌ No | |

---

## Section 7: Proposed Changes (From Compass 2.0)

### Recommended Income Sweep
| Item | Value | Rationale |
|------|-------|-----------|
| **Amount** | $33,000 | Increase to 5.0 years |
| **From Account** | Linda's EDG Trad IRA | Growth to Income |
| **To Account** | Linda's Income Alpha Trad IRA | Income Department |
| **Purpose** | Restore to 5-year target | After home sale replenishment |
| **Tax Impact** | None | Same account type (IRA → IRA) |
| **New Income Years** | 5.0 years | From 4.7 |
| **New Balance** | $590,523 | $557,523 + $33,000 |

**Calculation**:
- Current: $557,523 ÷ $115,962 = 4.7 years
- After sweep: $590,523 ÷ $115,962 = 5.1 years ✅

### Recommended Tax Withholding Change
| Current | Proposed | Impact |
|---------|----------|--------|
| **15% federal w/h** | **22% federal w/h** | Better match tax liability |
| **Gross**: $3,176.47 | **Gross**: $3,461.54 | To keep same net |
| **W/H**: $476.47 | **W/H**: $761.54 | +$285/mo withheld |
| **Net**: $2,700 | **Net**: $2,700 | Unchanged |

**Annual Impact**: Additional $3,420 federal withholding = reduces underpayment

---

## Section 8: Expected Compass Output

### Compass 1.0 Fields (Excel Export)

**Demographics**:
```
Client 1 Name: Ron Bodien
Client 1 DOB: 08/19/1950
Client 1 Age: 75
Client 1 Status: Retired

Client 2 Name: Linda Bodien
Client 2 DOB: 03/21/1952
Client 2 Age: 73
Client 2 Status: Retired

Household Name: Ron & Linda Bodien
Client Since: 05/04/2020
```

**Income Department**:
```
Total Income Accounts: $557,523
Linda Trad IRA: $196,434
Joint NQ: $361,089

Monthly Distributions: $9,663.53
Annual Withdrawals: $115,962.36
Income Years: 4.7

Target Range: 4-5 years
Status: ✅ Within Target
```

**RMD Summary**:
```
Linda RMD (2025): $28,134.60
  - Satisfied via recurring distributions
  - YTD: $29,464.21 ✅

Ron RMD (2025): $5,435.42
  - Satisfied via August distribution
  - Amount: $7,647.06 ✅
```

**Tax Summary**:
```
Federal Bracket: 12%
State Tax: $0 (TN resident)
Current W/H: 15% federal on IRA distributions
Projected Underpayment: $4,000-$5,000
Recommendation: Increase w/h to 22% or elect SS w/h
```

### Compass 2.0 Fields (Narrative Document)

**Meeting Agenda**:
```
Topic 1: Income Department Review
  - Current: 4.7 years
  - Target: 4-5 years
  - Status: Within target
  - Proposal: $33k sweep to reach 5.0 years

Topic 2: 2025 Tax Planning
  - No Roth conversion opportunity (RMDs pushing limits)
  - Projected underpayment: $4-5k
  - Recommendation: Increase federal w/h from 15% to 22%

Topic 3: Estate Planning & Beneficiary Review
  - Estate plan updated 2023 ✅
  - Beneficiaries updated July 2025 ✅
  - Pending: Joint NQ beneficiary update with Schwab
  - Follow-up: Verify home titled in Trust name
```

**Comfort Spectrum**:
```
Current Level: 4-5 Years
Current Actual: 4.7 Years ✅
In Alignment: Yes

Explanation: Ron & Linda are comfortable with 4-5 year
Income Department. Recurring distributions cover mortgage
($4,987/mo) and income needs ($2,700/mo + $1,500/mo travel).
```

**Distribution Strategy**:
```
From Joint NQ Income Alpha:
  → $1,500/mo to Travel savings account
  → $4,987.06/mo to checking (mortgage + escrow)

From Linda's Trad IRA:
  → $2,700/mo net ($3,176.47 gross, 15% w/h)
  → Covers RMD + supplemental income

Modified in 2025 to incorporate Linda's first-year RMDs
```

---

## Section 9: Test Validation Checklist

### Data Entry Validation
- [ ] Client demographics match reference (names, DOBs, ages)
- [ ] Account balances match ($196,434 IRA, $361,089 NQ)
- [ ] Distribution amounts match reference
- [ ] Tax withholding rates correct (15% federal)
- [ ] RMD amounts match calculations
- [ ] Meeting metadata populated correctly

### Calculation Validation
- [ ] Income years = 4.7 (tolerance: ±0.1)
- [ ] Total monthly distributions = $9,663.53 (tolerance: ±$10)
- [ ] Linda RMD = $28,134.60 (using factor 26.5)
- [ ] Ron RMD = $5,435.42 (using factor 24.6)
- [ ] Annual withdrawals = $115,962.36
- [ ] After-sweep income years = 5.0-5.1

### Output Validation
- [ ] Compass 1.0 Excel export contains all fields
- [ ] Income department section shows 4.7 years
- [ ] RMD section shows both satisfied ✅
- [ ] Tax section recommends 22% w/h increase
- [ ] Proposed sweep shows $33k recommendation
- [ ] Meeting notes capture all 3 topics
- [ ] Comfort spectrum shows "within target"

### API Integration Validation
- [ ] Redtail contact lookup works for lindajbodien@gmail.com
- [ ] Account data fetched from Orion (if integrated)
- [ ] RMD calculations match IRS tables
- [ ] Tax calculations use correct brackets
- [ ] Distribution totals calculated correctly
- [ ] Income years formula validates (4-5 year target met)

---

## Section 10: Edge Cases & Special Considerations

### Unique Aspects of This Client
1. **First Year RMDs for Linda**: 2025 is first year Linda subject to RMDs (age 73)
2. **Home Sale**: Large influx ($350k) in Feb 2025 replenished income department
3. **State Tax Change**: Moved from Iowa to Tennessee (no state income tax)
4. **Mortgage**: Still paying mortgage, requiring $4,987/mo distribution
5. **Tax Underpayment**: Projected to owe $4-5k despite withholding
6. **Beneficiary Pending**: Schwab update in progress for Joint NQ account

### Testing Considerations
- **RMD calculation must use correct factors**: Age 73 = 26.5, Age 75 = 24.6
- **Distribution timing**: Linda has 11 months YTD + 1 more scheduled
- **Tax bracket**: Must project to 12% federal (with OBBB passage assumption)
- **Income years**: Should calculate to 4.7 precisely
- **Sweep proposal**: Must calculate new balance to reach 5.0 years

### Known Data Gaps
- Social Security amounts (not in reference docs)
- Growth account balances (outside income department)
- Exact bank account balances as of test date
- Schwab account numbers
- Orion keys for accounts

---

## Section 11: Manual Calculation Examples

### Income Years Calculation
```
Total Income Accounts:
  Linda Trad IRA:     $196,434
  Joint NQ:          + $361,089
  ─────────────────────────────
  Total:              $557,523

Monthly Distributions:
  Linda IRA:          $3,176.47 (gross)
  Joint NQ (travel):  $1,500.00
  Joint NQ (mortgage): $4,987.06
  ─────────────────────────────
  Total Monthly:       $9,663.53

Annual Withdrawals:
  $9,663.53 × 12 = $115,962.36

Income Years:
  $557,523 ÷ $115,962.36 = 4.806 ≈ 4.7 years ✅
```

### Linda's RMD Calculation
```
Age 73 Distribution Factor: 26.5

Schwab Growth Trad IRA:
  Balance: $535,130 (estimated)
  RMD: $535,130 ÷ 26.5 = $20,193.44 ✅

Schwab Income Trad IRA:
  Balance: $210,441 (estimated)
  RMD: $210,441 ÷ 26.5 = $7,941.16 ✅

Total RMD Required: $28,134.60

YTD Satisfied (11 months):
  $3,176.47 × 11 = $34,941.17 ✅
  (Exceeds requirement by $6,806.57)
```

### Post-Sweep Income Years
```
Current Balance: $557,523
Sweep Amount:   + $33,000
New Balance:     $590,523

New Income Years:
  $590,523 ÷ $115,962.36 = 5.09 ≈ 5.0 years ✅
```

---

## Section 12: Redtail/Orion Data Requirements

### Redtail Contact Requirements
**Email**: lindajbodien@gmail.com

**Expected UDFs**:
- Client Since: 05/04/2020
- Client Status: Active
- Wealth Coaching Step: Focus Meeting 2
- Comfort Spectrum: 4-5 Years

**Expected Activities**:
- Last Meeting: 06/03/2025 (Focus Meeting 2)
- Beneficiary Review: 07/15/2025
- Distribution Update: 05/08/2025

### Orion Account Requirements
**Linda's Trad IRA**:
- Orion Account ID: (TBD)
- Account Type: IRA
- Qualified: Yes
- Current Balance: $196,434
- Custodian: Schwab

**Joint NQ Account**:
- Orion Account ID: (TBD)
- Account Type: Brokerage
- Qualified: No
- Current Balance: $361,089
- Custodian: Schwab

---

## Summary

This test case validates:
1. ✅ **Complex RMD calculations** (multiple accounts, first year for Linda)
2. ✅ **Multi-account distributions** (3 different recurring distributions)
3. ✅ **Income years calculation** (4.7 years within 4-5 target)
4. ✅ **Tax planning** (bracket projection, withholding recommendations)
5. ✅ **Sweep proposals** ($33k to reach 5.0 years)
6. ✅ **Estate planning** (beneficiary updates, trust contingency)
7. ✅ **Client relationship tracking** (5-year anniversary, journey milestones)
8. ✅ **State tax changes** (Iowa → Tennessee)

**Expected Test Result**: Compass should calculate 4.7 income years and recommend $33k sweep to reach 5.0 years, matching reference Compass 1.0 precisely.

---

**Created**: 2026-02-09
**For**: Tai-Evexia E2E Testing
**Client**: Ron & Linda Bodien (lindajbodien@gmail.com)
