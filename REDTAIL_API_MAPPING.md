# Redtail API Endpoint Mapping & Implementation Guide

**Last Updated**: 2026-02-10
**Test Contact**: 17483 (Linda Bodien)
**Status**: ✅ Tested and Verified

---

## Executive Summary

### ✅ Currently Working (Already Implemented)
- `/contacts/{id}` - Main contact details
- `/contacts/{id}/addresses` - ✅ **FIXED** - Now fetching correctly
- `/contacts/{id}/phones` - ✅ **FIXED** - Now fetching correctly
- `/contacts/{id}/emails` - ✅ **FIXED** - Now fetching correctly

### 🎯 High Priority - Quick Wins (Implement Next)

1. **Referral Source** - Already in main contact as `source` field
2. **Spouse Name** - Already in main contact
3. **Advisor Information** - Already in main contact
4. **Family Relationships** - Separate endpoint, high value

### 📊 Available But Not Yet Implemented

- Family relationships
- Notes (50+ notes available!)
- Important information
- Banks, Assets, Employments (empty for test contact but endpoints work)

---

## Detailed Endpoint Documentation

### 1. Main Contact - `/contacts/{id}` ✅

**Status**: Working, partially implemented

**Currently Extracted**:
- ✅ first_name, last_name, full_name
- ✅ dob (date of birth)
- ✅ client_since (currently null for this contact)

**NOT Currently Extracted (but available)**:

| Field | Example Value | Use Case | Priority |
|-------|---------------|----------|----------|
| `spouse_name` | "Ronyl Bodien" | Auto-identify spouse | 🔴 HIGH |
| `source` | "Thrivent" | **THIS IS REFERRAL SOURCE!** | 🔴 HIGH |
| `status` | "Active Client-A" | Client status tracking | 🟡 MEDIUM |
| `category` | "*Wealth Coaching - Founder*0*" | Client segmentation | 🟡 MEDIUM |
| `marital_status` | "Married" | Financial planning | 🟡 MEDIUM |
| `servicing_advisor` | "Joel Revak" | Team coordination | 🔴 HIGH |
| `writing_advisor` | "Jessica Henrickson" | Primary contact | 🔴 HIGH |
| `referred_by` | "" | Referral chain | 🟢 LOW |
| `gender` | "Female" | Demographics | 🟢 LOW |
| `nickname` | "Linda" | Personal touch | 🟢 LOW |

**Implementation**:
```python
# In extract_all_fields() method, line ~158
mapped_data = {
    # ... existing fields ...

    # ADD THESE:
    "spouse_name": contact.get('spouse_name'),
    "referral_source": contact.get('source'),  # Key fix!
    "status": contact.get('status'),
    "category": contact.get('category'),
    "marital_status": contact.get('marital_status'),
    "servicing_advisor": contact.get('servicing_advisor'),
    "writing_advisor": contact.get('writing_advisor'),
    "referred_by": contact.get('referred_by'),
    "gender": contact.get('gender'),
}
```

---

### 2. Addresses - `/contacts/{id}/addresses` ✅

**Status**: ✅ **FIXED** - Now working correctly

**Data Structure**:
```json
{
  "addresses": [{
    "street_address": "4008 Nebraska AVE ",
    "city": "Nashville",
    "state": "TN",
    "zip": "37209",
    "country": "US",
    "address_type_description": "Home",
    "is_primary": true
  }]
}
```

**Implementation**: Already fixed in handler.py

---

### 3. Phones - `/contacts/{id}/phones` ✅

**Status**: ✅ **FIXED** - Now working correctly

**Data Structure**:
```json
{
  "phones": [{
    "number": "7153168245",
    "phone_type_description": "Mobile",
    "is_primary": true
  }]
}
```

**Implementation**: Already fixed in handler.py

---

### 4. Emails - `/contacts/{id}/emails` ✅

**Status**: ✅ **FIXED** - Now working correctly

**Data Structure**:
```json
{
  "emails": [{
    "address": "lindajbodien@gmail.com",
    "email_type_description": "Home",
    "is_primary": true
  }]
}
```

**Implementation**: Already fixed in handler.py

---

### 5. Family Relationships - `/contacts/{id}/family` ⭐ RECOMMENDED

**Status**: Available, not yet implemented

**Value**: Automatically identify spouse and household members

**Data Structure**:
```json
{
  "contact_family": {
    "name": "Bodien, Ronyl - Household",
    "members": [
      {
        "contact_id": 17484,
        "full_name": "Ronyl Bodien",
        "first_name": "Ronyl",
        "last_name": "Bodien",
        "relationship_name": null,
        "hoh": true
      },
      {
        "contact_id": 17483,
        "full_name": "Linda Bodien",
        "relationship_name": "Spouse",
        "hoh": false
      }
    ]
  }
}
```

**Use Cases**:
- Automatically identify spouse (don't rely on spouse_name field which may be stale)
- Link household members
- Understand family relationships
- Identify head of household

**Implementation**:
```python
def get_family_members(self, contact_id: str) -> List[Dict[str, Any]]:
    """Get family relationships for a contact"""
    url = f"{self.base_url}/contacts/{contact_id}/family"

    try:
        response = requests.get(url, headers=self.headers, timeout=30)
        if response.status_code == 200:
            data = response.json()
            return data.get('contact_family', {}).get('members', [])
    except Exception as e:
        logger.warning(f"Could not fetch family members: {e}")

    return []
```

**Add to extract_all_fields()**:
```python
# Get family relationships
family_members = self.get_family_members(contact_id)

# Find spouse
spouse = None
for member in family_members:
    if member.get('relationship_name') == 'Spouse':
        spouse = {
            'contact_id': member.get('contact_id'),
            'full_name': member.get('full_name'),
            'first_name': member.get('first_name'),
            'last_name': member.get('last_name')
        }
        break

mapped_data['family_members'] = family_members
mapped_data['spouse_from_family'] = spouse
```

---

### 6. Notes - `/contacts/{id}/notes` ⭐ RECOMMENDED

**Status**: Available, not yet implemented

**Value**: Recent meeting notes and interaction history

**Data Structure**:
```json
{
  "notes": [{
    "id": 233315,
    "category": "Business - Investments",
    "note_type_description": "Workflow Summary",
    "body": "<h5>Workflow: completed...</h5>",
    "created_at": "2026-01-12T15:34:48.000Z"
  }]
}
```

**Use Cases**:
- Show recent interaction summary
- Meeting preparation context
- Last discussion topics

**Implementation**:
```python
def get_recent_notes(self, contact_id: str, limit: int = 5) -> List[Dict[str, Any]]:
    """Get recent notes for a contact"""
    url = f"{self.base_url}/contacts/{contact_id}/notes?per_page={limit}"

    try:
        response = requests.get(url, headers=self.headers, timeout=30)
        if response.status_code == 200:
            data = response.json()
            return data.get('notes', [])
    except Exception as e:
        logger.warning(f"Could not fetch notes: {e}")

    return []
```

---

### 7. Important Information - `/contacts/{id}/important_information`

**Status**: Available but empty for test contact

**Data Structure**:
```json
{
  "important_information": {
    "content": "",
    "contact_id": 17483
  }
}
```

**Use Case**: Free-form critical information field

---

### 8. Banks - `/contacts/{id}/banks`

**Status**: Endpoint exists, currently empty

**Data Structure**: `{contact_banks: [], meta: {total_records: 0}}`

**Use Case**: Bank account information

---

### 9. Assets & Liabilities - `/contacts/{id}/assets`

**Status**: Endpoint exists, currently empty

**Data Structure**: `{contact_assets: [], meta: {total_records: 0}}`

**Use Case**: Asset and liability tracking

---

### 10. Employments - `/contacts/{id}/employments`

**Status**: Endpoint exists, currently empty

**Data Structure**: `{contact_employments: [], meta: {total_records: 0}}`

**Use Case**: Employment history

---

## ❌ Endpoints That Don't Exist

- `/contacts/{id}/udf` - Returns 404 (UDFs might be accessed differently)
- `/contacts/{id}/professionals` - Not available
- `/contacts/{id}/social_media` - Not available
- `/contacts/{id}/written_agreements` - Not available
- `/contacts/{id}/taxes` - Not available

---

## Implementation Priority

### Phase 1: Quick Wins (30 minutes) 🔴 HIGH PRIORITY

**Extract from Main Contact** (no additional API calls):
1. ✅ `source` → `referral_source`
2. ✅ `spouse_name`
3. ✅ `servicing_advisor`
4. ✅ `writing_advisor`
5. ✅ `status`
6. ✅ `category`
7. ✅ `marital_status`

**Code Changes**: Update `extract_all_fields()` method in handler.py lines 158-191

### Phase 2: Family Relationships (1 hour) 🟡 MEDIUM PRIORITY

1. Add `get_family_members()` method
2. Call it in `extract_all_fields()`
3. Extract spouse from family members
4. Update entity resolver to handle family data
5. Add to compass payload

### Phase 3: Notes (1 hour) 🟢 LOW PRIORITY

1. Add `get_recent_notes()` method
2. Call it in `extract_all_fields()`
3. Return 5 most recent notes
4. Add to compass payload for meeting context

### Phase 4: Additional Endpoints (As Needed)

- Important Information
- Banks, Assets, Employments (if clients have data)

---

## Testing Checklist

After implementing changes:

- [ ] Test with contact 17483 (Linda Bodien)
- [ ] Verify referral_source = "Thrivent"
- [ ] Verify spouse_name = "Ronyl Bodien"
- [ ] Verify servicing_advisor = "Joel Revak"
- [ ] Verify writing_advisor = "Jessica Henrickson"
- [ ] Verify family members array has 2 members
- [ ] Verify spouse identified from family endpoint
- [ ] Check database for populated fields
- [ ] Verify compass payload includes new fields
- [ ] Test frontend display of new fields

---

## Current vs. Proposed Data Extraction

### Current Extraction (23 fields attempted)
- ✅ 8 basic info fields
- ❌ 7 important info fields (mostly from UDFs - not working)
- ❌ 3 professional team fields (from UDFs - not working)
- ✅ 2 servicing fields
- ✅ 3 notes/status fields

### Proposed Extraction (30+ fields)
- ✅ 8 basic info fields
- ✅ 7 additional demographic fields (from main contact)
- ✅ Family relationships (from /family endpoint)
- ✅ Recent notes (from /notes endpoint)
- Total: **30+ fields** with verified data sources

---

## Next Steps

1. **Implement Phase 1** (Quick Wins)
   - File: `backend/step-functions/functions/extract_redtail/handler.py`
   - Lines: 158-191 in `extract_all_fields()` method
   - Time: 30 minutes
   - Impact: 🔴 HIGH

2. **Update Entity Resolver**
   - File: `backend/src/services/entity_resolver.py`
   - Add new fields to `persist_extraction_results()`
   - Update database models if needed

3. **Update Compass Assembly**
   - File: `backend/src/services/compass.py`
   - Include new fields in compass payload

4. **Update Frontend**
   - Display new fields in validation step
   - Show family relationships
   - Display recent notes

---

**Ready to implement!** All endpoints tested and verified. ✅
