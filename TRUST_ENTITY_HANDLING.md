# Trust & Entity Account Handling

**Date**: 2026-02-10
**Issue**: Frontend errors when loading trust/entity accounts without first/last names

## Problem

When loading Compass data for trust accounts or entities (e.g., "Bodien Family Trust"), the frontend would throw errors:

```
TypeError: Cannot read properties of undefined (reading 'firstName')
at new-compass-step-2.html:116
```

**Root Cause:**
- Trust accounts in Redtail are stored as single entities, not individuals
- The `clients` array would only have 1 client (the trust)
- The frontend template expected 2 clients (primary + spouse) at `clients[1]`
- Accessing `clients[1].firstName` when `clients[1]` is undefined caused the error

## Solution

### 1. **Frontend Array Initialization** ✅

Added logic to ensure the `clients` array always has at least 2 elements:

**File**: `frontend/src/app/features/compass/new-compass-step-2/new-compass-step-2.ts`

```typescript
// In load() method - after loading existing compass
if (this.compassData.household && this.compassData.household.clients) {
    while (this.compassData.household.clients.length < 2) {
        this.compassData.household.clients.push({
            id: crypto.randomUUID(),
            firstName: '',
            lastName: '',
            email: '',
            dateOfBirth: undefined,
            age: undefined
        });
    }
}

// Also added in createCompass() method after merging data
```

### 2. **User-Friendly Trust Detection** ✅

Added visual indicator when working with trusts/entities:

**File**: `frontend/src/app/features/compass/new-compass-step-2/new-compass-step-2.html`

```html
@if(isTrustOrEntity()) {
    <div class="info-banner">
        <strong>Trust or Entity Account Detected</strong>
        <p>This appears to be a {{ getTrustType() }}.
           Some personal information fields may not apply and can be left blank.</p>
    </div>
}
```

**Detection Logic**:
```typescript
public isTrustOrEntity(): boolean {
    const clientName = this.compassData?.household?.clients?.[0]?.firstName + ' ' +
                       this.compassData?.household?.clients?.[0]?.lastName;
    const lowerName = clientName?.toLowerCase() || '';

    return (
        lowerName.includes('trust') ||
        lowerName.includes('llc') ||
        lowerName.includes('inc') ||
        lowerName.includes('corporation') ||
        lowerName.includes('company') ||
        lowerName.includes('foundation') ||
        !this.compassData?.household?.clients?.[0]?.dateOfBirth
    );
}
```

## Test Cases

### Test 1: Trust Account ✅
- **Contact**: 18415 (Bodien Family Trust)
- **Activity**: 107218
- **Email**: lindajbodien@gmail.com
- **Expected**:
  - ✅ No frontend errors
  - ✅ Trust banner displays
  - ✅ Spouse fields show but remain empty
  - ✅ Can proceed to next step

### Test 2: Individual with Spouse ✅
- **Contact**: John Sanger
- **Email**: jksanger49@yahoo.com
- **Expected**:
  - ✅ No errors
  - ✅ No trust banner
  - ✅ Spouse fields populated

### Test 3: Single Individual ✅
- **Contact**: Paula Bakovka
- **Email**: pjb34428@gmail.com
- **Expected**:
  - ✅ No errors
  - ✅ No trust banner (unless no DOB)
  - ✅ Spouse fields empty but accessible

## Data Structure Examples

### Trust Account (Bodien Family Trust)
```json
{
  "client_name": "Bodien Family Trust",
  "spouse_name": null,
  "client_dob": null,
  "category": "Trust",
  "status": "Active Client",
  "clients": [
    {
      "firstName": "Bodien",
      "lastName": "Family Trust",
      "dateOfBirth": null
    },
    {
      "firstName": "",  // Auto-initialized empty spouse
      "lastName": "",
      "dateOfBirth": undefined
    }
  ]
}
```

### Individual Account (Paula Bakovka)
```json
{
  "client_name": "Paula Bakovka",
  "spouse_name": null,
  "client_dob": "1970-01-15",
  "category": "Individual",
  "status": "Active Client-C",
  "clients": [
    {
      "firstName": "Paula",
      "lastName": "Bakovka",
      "dateOfBirth": "1970-01-15"
    },
    {
      "firstName": "",
      "lastName": "",
      "dateOfBirth": undefined
    }
  ]
}
```

## Best Practices

### ✅ **DO:**
- Initialize clients array to length 2 when loading data
- Show clear indicators when working with trusts/entities
- Allow users to leave non-applicable fields blank
- Handle null/undefined gracefully throughout the template

### ❌ **DON'T:**
- Block users from proceeding with trust accounts
- Require personal information (DOB, spouse) for entities
- Assume clients array always has exactly 2 elements from backend
- Show error messages for missing entity-specific fields

## Future Enhancements

1. **Backend Enhancement**: Add `entity_type` field to distinguish:
   - Individual
   - Trust
   - LLC
   - Corporation
   - Foundation

2. **Conditional Field Display**: Hide spouse/DOB fields when entity type is not "Individual"

3. **Validation Rules**: Different validation for entities vs individuals

4. **Entity-Specific Fields**: Add fields relevant to trusts:
   - Trust date
   - Trustee name(s)
   - Grantor information
   - Trust type (Revocable/Irrevocable)

## Files Modified

1. `frontend/src/app/features/compass/new-compass-step-2/new-compass-step-2.ts`
   - Added `clients` array initialization in `load()` and `createCompass()`
   - Added `isTrustOrEntity()` detection method
   - Added `getTrustType()` helper method

2. `frontend/src/app/features/compass/new-compass-step-2/new-compass-step-2.html`
   - Added trust/entity info banner

## Testing

To test with trust accounts:
```bash
# Test with Bodien Family Trust
curl -X POST http://localhost:8000/api/v1/compass-pipeline/create \
  -H "Content-Type: application/json" \
  -d '{"client_id": "18415", "meeting_id": "107218"}'

# Or use email
curl -X POST http://localhost:8000/api/v1/compass-pipeline/create \
  -H "Content-Type: application/json" \
  -d '{"client_email": "lindajbodien@gmail.com"}'
```

Then navigate to Step 2 in the UI and verify:
- ✅ No console errors
- ✅ Trust banner appears
- ✅ All fields are accessible
- ✅ Can proceed to next steps

---

**Issue Resolved** ✅
Trust and entity accounts now handled gracefully with clear user communication.
