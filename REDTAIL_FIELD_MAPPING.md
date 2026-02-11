# Redtail Contact Data → Compass Form Field Mapping

**Test Case**: Bodien Family Trust (Contact ID: 18415)
**Date**: 2026-02-09

---

## Data Retrieved from Redtail

### GET `/api/v1/crm/contacts/18415`

```json
{
  "contactId": "18415",
  "category": "Trust",
  "status": "Active Client",
  "clientSince": "2023-07-27",
  "servicingAdvisor": "Joel Revak",
  "writingAdvisor": "Jessica Henrickson",
  "referredBy": "SSN 501-58-9244",

  "_raw": {
    "company_name": "Bodien Family Trust",
    "full_name": "Bodien Family Trust",
    "type": "Trust",
    // ... (see actual API response)
  }
}
```

---

## Field Mapping to Compass Inputs

### Household/Client Information

| Compass Field | Redtail Field | Value from 18415 | Notes |
|---------------|---------------|------------------|-------|
| **Client Name** | `company_name` or `full_name` | "Bodien Family Trust" | For Trust type contacts |
| **First Name** | `first_name` | null | Not applicable for Trust |
| **Last Name** | `last_name` | null | Not applicable for Trust |
| **Contact Type** | `category` or `type` | "Trust" | Trust/Individual/Corporate |
| **Status** | `status` | "Active Client" | Active/Inactive/Prospect |
| **Client Since** | `client_since` | "2023-07-27" | Relationship start date |
| **Servicing Advisor** | `servicing_advisor` (from raw) | "Joel Revak" | Primary advisor |
| **Writing Advisor** | `writing_advisor` (from raw) | "Jessica Henrickson" | Secondary advisor |
| **Referred By** | `referred_by` | "SSN 501-58-9244" | Referral source |
| **Email** | `emails[0].address` | null (check raw data) | Primary email |
| **Phone** | `phones[0].number` | null (check raw data) | Primary phone |
| **Address** | `addresses[0]` | null (check raw data) | Primary address |

### Missing Individual Contact Data

**Issue**: Contact 18415 is a Trust entity, not the individual clients (Ron & Linda Bodien).

**Solutions**:
1. **Search for related contacts** by email (lindajbodien@gmail.com)
2. **Look for related parties** in the Trust contact (Redtail may have relationships)
3. **Use the test data** from reference documents for Ron & Linda

---

## Recommended API Flow for Form Pre-Population

### Option 1: Search by Email (Recommended)

```bash
# Step 1: Search for contact by email
GET /api/v1/households?client_email=lindajbodien@gmail.com

# Step 2: Get full contact details
GET /api/v1/crm/contacts/{contact_id}

# Step 3: Pre-populate form with contact data
```

### Option 2: Get Activity's Linked Contacts

```bash
# Step 1: Get activity details
GET /api/v1/crm/activities/107218

# Response includes:
{
  "linked_contacts": [
    {
      "contact_id": 18415,
      "full_name": "Bodien Family Trust"
    }
  ]
}

# Step 2: Get each linked contact's details
GET /api/v1/crm/contacts/18415

# Step 3: Find individual contacts related to trust
# (May require additional Redtail API calls for relationships)
```

---

## Compass Form Fields Mapping

### Section 1: Demographics

| UI Field | Redtail API Path | Example Value |
|----------|------------------|---------------|
| Client 1 Name | `first_name` + `last_name` or `company_name` | "Bodien Family Trust" |
| Client 1 DOB | `dob` | null |
| Client 1 Email | `emails[0].address` | (needs raw data check) |
| Client 1 Phone | `phones[0].number` | (needs raw data check) |
| Client 2 Name | Related contact (spouse_name or linked) | (needs lookup) |
| Client 2 DOB | Related contact | (needs lookup) |
| Household Name | Derived from contact name | "Bodien Family" |
| Client Since | `client_since` | "2023-07-27" |
| Referral Source | `referred_by` or `source` | "SSN 501-58-9244" |
| Address | `addresses[0].{street,city,state,zip}` | (needs raw data check) |

### Section 2: Advisor/Team Information

| UI Field | Redtail API Path | Example Value |
|----------|------------------|---------------|
| Servicing Advisor | `servicing_advisor` (raw) | "Joel Revak" |
| Writing Advisor | `writing_advisor` (raw) | "Jessica Henrickson" |
| Team Members | From activity `attendees` | ["Jonathan Walling"] |

### Section 3: Meeting Information (from Activity)

| UI Field | Redtail API Path | Example Value |
|----------|------------------|---------------|
| Meeting Date | `activities/{id}.start_date` | "2025-10-17" |
| Meeting Subject | `activities/{id}.subject` | "Transfer Any Residual..." |
| Meeting Location | `activities/{id}.location` | "" (empty) |
| Meeting Type | Derived from subject | "Account Transfer" |
| Attendees | `activities/{id}.attendees` | ["Jonathan Walling"] |

---

## Current Issue: Trust vs Individual Contact

### The Problem

The URL parameters point to:
- **householdId**: 18415 = "Bodien Family Trust" (entity, not person)
- **activityId**: 107218 = Activity linked to the trust

But the Compass form expects **individual clients** (Ron & Linda Bodien), not a trust entity.

### The Solution

You need to find the **individual contacts** (Ron & Linda) that are related to this trust. Options:

#### Option A: Search by Email

```bash
# Search for Linda by email
curl "http://localhost:8000/api/v1/households?client_email=lindajbodien@gmail.com"
```

This should return Linda's individual contact, which may have:
- firstName: "Linda"
- lastName: "Bodien"
- dob: "1952-03-21"
- Linked relationships to Ron Bodien and Bodien Family Trust

#### Option B: Get Redtail Contact Relationships

Redtail API has a relationships endpoint:
```bash
GET https://crm.redtailtechnology.com/api/public/v1/contacts/18415/relationships
```

This would return:
- Related individual contacts (Ron, Linda)
- Their contact IDs for further lookup

#### Option C: Manual Test Data

For testing purposes, use the data from your reference documents:
- Ron Bodien: DOB 8/19/1950 (age 75)
- Linda Bodien: DOB 3/21/1952 (age 73), email lindajbodien@gmail.com

---

## Updated API Endpoint Needed

### GET `/api/v1/crm/contacts/{contact_id}/related-individuals`

**Purpose**: Get individual persons related to a Trust or Corporate entity

**Returns**:
```json
{
  "primaryContact": {
    "contactId": "...",
    "firstName": "Linda",
    "lastName": "Bodien",
    "dob": "1952-03-21",
    "email": "lindajbodien@gmail.com",
    "relationship": "Trustee"
  },
  "relatedContacts": [
    {
      "contactId": "...",
      "firstName": "Ron",
      "lastName": "Bodien",
      "dob": "1950-08-19",
      "relationship": "Trustee"
    }
  ]
}
```

---

## Summary

### What Works ✅
- GET `/api/v1/crm/contacts/{contact_id}` fetches Redtail data
- GET `/api/v1/crm/activities/{activity_id}` fetches activity data
- Backend can retrieve contact information

### What's Missing ❌
- **Individual contacts** for Ron & Linda (only have Trust entity)
- **Form pre-population logic** in frontend
- **Contact relationships API** to find individuals linked to trust
- **Frontend component** to fetch and populate form on load

### Next Steps

1. **Immediate**: Test with Linda's individual contact
   ```bash
   # Search by her email to find her individual contact ID
   curl "http://localhost:8000/api/v1/households?client_email=lindajbodien@gmail.com"
   ```

2. **Short-term**: Add relationship lookup
   - Create endpoint to get individuals related to a trust
   - Update frontend to fetch and pre-populate form

3. **Long-term**: Implement full pre-population
   - Frontend calls contact API on page load
   - Populates all form fields automatically
   - Shows loading state while fetching

---

## Test Commands

```bash
# Get trust contact
curl "http://localhost:8000/api/v1/crm/contacts/18415" | jq .

# Get activity details
curl "http://localhost:8000/api/v1/crm/activities/107218" | jq .

# Search for Linda's individual contact
curl "http://localhost:8000/api/v1/households?client_email=lindajbodien@gmail.com" | jq .

# Get activity's compass-ready data
curl "http://localhost:8000/api/v1/crm/activities/107218/compass-data" | jq .
```

---

**Created**: 2026-02-09
**For**: Redtail → Compass Form Integration
**Status**: Backend endpoint ready, frontend pre-population needed
