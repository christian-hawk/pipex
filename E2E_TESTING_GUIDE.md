# End-to-End Compass Testing Guide

**Date**: 2026-02-10
**Purpose**: Verify complete compass workflow after schema alignment

---

## 🚀 Quick Start

### 1. Start All Services

```bash
cd /Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia

# Start Docker Desktop first (if not running)
# Then start all services
docker-compose up -d

# Wait for services to be healthy (~30 seconds)
docker-compose ps

# Check backend health
curl http://localhost:8000/api/v1/health

# Check frontend
open http://localhost:4200
```

**Expected Output**:
```
NAME                    STATUS          PORTS
evexia-backend         Up (healthy)    0.0.0.0:8000->8000/tcp
evexia-frontend        Up              0.0.0.0:4200->4200/tcp
evexia-postgres        Up (healthy)    0.0.0.0:5432->5432/tcp
```

---

## 🧪 Test Scenarios

### Scenario 1: API-Only Test (Backend Verification)

**Test the complete API workflow without UI:**

#### Step 1.1: Search for Client/Activity

```bash
# List available activities
curl -s "http://localhost:8000/api/v1/activities?limit=10" | jq '.'

# Example: Get activities for a specific household
curl -s "http://localhost:8000/api/v1/activities?household_id=YOUR_HOUSEHOLD_ID" | jq '.data[0]'
```

**Expected**: List of activities with `id`, `meetingDate`, `clientNames`, etc.

#### Step 1.2: Create Compass

```bash
# Create compass from activity (use activity ID from above)
curl -s -X POST http://localhost:8000/api/v1/compass \
  -H "Content-Type: application/json" \
  -d '{"activityId": "108722"}' | jq '.' > /tmp/compass_response.json

# View the created compass
cat /tmp/compass_response.json | jq '.id, .status, .household.clients[0] | {firstName, lastName, email, phone}'
```

**Expected Output**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "draft",
  "household": {
    "clients": [
      {
        "firstName": "John",
        "lastName": "Smith",
        "email": "john@example.com",
        "phone": "+1-555-0123"
      }
    ],
    "contactInfo": {
      "phone": "+1-555-1234",
      "email": "household@example.com",
      "address": "123 Main St, City, ST 12345",
      "clientSince": "2020-01-15"
    },
    "maritalStatus": "Married",
    "gender": "Male",
    "referredBy": "Jane Doe",
    "servicingAdvisor": "Sarah Johnson",
    "writingAdvisor": "Mike Chen"
  }
}
```

#### Step 1.3: Verify All Fields Present

```bash
# Check client-level fields
cat /tmp/compass_response.json | jq '.household.clients[0]' | jq 'keys'

# Expected: ["dateOfBirth", "dateOfRetirement", "email", "firstName", "hasCapacityIssues", "id", "isVulnerable", "isTaxSensitive", "lastName", "phone"]

# Check household-level fields
cat /tmp/compass_response.json | jq '.household' | jq 'keys'

# Expected: includes "contactInfo", "maritalStatus", "gender", "referredBy", "servicingAdvisor", "writingAdvisor"

# Verify Phase 2 fields specifically
cat /tmp/compass_response.json | jq '.household | {maritalStatus, gender, referredBy, servicingAdvisor, writingAdvisor}'
```

**Expected**: All 5 Phase 2 fields present (may be null if not populated in database)

#### Step 1.4: Update Phase 2 Fields via PATCH

```bash
# Get compass ID
COMPASS_ID=$(cat /tmp/compass_response.json | jq -r '.id')

# Update Phase 2 fields
curl -s -X PATCH "http://localhost:8000/api/v1/compass/$COMPASS_ID" \
  -H "Content-Type: application/json" \
  -d '{
    "household": {
      "maritalStatus": "Married",
      "gender": "Male",
      "referredBy": "John Doe",
      "servicingAdvisor": "Sarah Johnson",
      "writingAdvisor": "Mike Chen",
      "contactInfo": {
        "phone": "+1-555-9999"
      }
    }
  }' | jq '.household | {maritalStatus, gender, servicingAdvisor, contactInfo}'
```

**Expected**: Updated values returned

#### Step 1.5: Generate Excel Export

```bash
# Generate Excel file
curl -s -o "/tmp/compass_$COMPASS_ID.xlsx" \
  "http://localhost:8000/api/v1/compass/$COMPASS_ID/excel"

# Check file was created
ls -lh "/tmp/compass_$COMPASS_ID.xlsx"

# Open in Excel/Numbers
open "/tmp/compass_$COMPASS_ID.xlsx"
```

**Expected**: Valid Excel file with multiple sheets (Summary, Portfolio, Income, Tax, Estate, Meeting Notes)

**Verify in Excel**:
- [ ] Executive Summary shows client name, email
- [ ] Contact info shows phone number
- [ ] Portfolio Details has account information
- [ ] Income Planning sheet exists
- [ ] Estate Planning sheet has POA/beneficiary info
- [ ] Meeting Notes sheet has agenda items

#### Step 1.6: Generate Word Export

```bash
# Generate Word document
curl -s -o "/tmp/compass_$COMPASS_ID.docx" \
  "http://localhost:8000/api/v1/compass/$COMPASS_ID/doc"

# Check file was created
ls -lh "/tmp/compass_$COMPASS_ID.docx"

# Open in Word
open "/tmp/compass_$COMPASS_ID.docx"
```

**Expected**: Valid Word document with compass content

---

### Scenario 2: Frontend UI Test (Full E2E)

**Test the complete workflow through the UI:**

#### Step 2.1: Access Frontend

```bash
# Open frontend
open http://localhost:4200

# Or navigate manually to:
# http://localhost:4200/app/compass/new?activityId=108722
```

#### Step 2.2: Login

**Credentials** (from previous conversation):
- Email: `admin@evexia.com`
- Password: `admin123`

**Expected**: Redirect to compass interface

#### Step 2.3: Create New Compass

**Option A: Direct URL with Activity ID**
```
http://localhost:4200/app/compass/new?activityId=108722
```

**Option B: Search for Client**
1. Navigate to Households or Search
2. Find a household
3. Select "Create Compass" for a meeting

**Expected**: Compass creation wizard starts (5 steps)

#### Step 2.4: Test Step 1 - Meeting Information

**Verify**:
- [ ] Meeting date is populated from activity
- [ ] Attendees list is available
- [ ] Prepared by / Reviewed by fields work
- [ ] Can proceed to Step 2

#### Step 2.5: Test Step 2 - Data Validation ⭐ **Critical Test**

**This is where Phase 2 fields are!**

**Verify Basic Information Section**:
- [ ] Client 1 Name, DOB, Retirement Date populated
- [ ] Client 2 (if applicable) populated
- [ ] Email field shows client email
- [ ] All fields can be edited

**Verify Important Contacts Section**:
- [ ] Phone field populated
- [ ] Address field populated
- [ ] Contact info can be edited

**Verify Demographics & Advisors Section** (Phase 2):
- [ ] Section exists and can be expanded
- [ ] Marital Status dropdown works
  - Options: Single, Married, Divorced, Widowed, Separated, Domestic Partnership
- [ ] Gender dropdown works
  - Options: Male, Female, Non-binary, Prefer not to say
- [ ] Referred By text input works
- [ ] Servicing Advisor text input works
- [ ] Writing Advisor text input works

**Test Auto-Save**:
1. Change Marital Status to "Married"
2. Wait 1 second (auto-save triggers)
3. Check browser console for "Auto-save successful" or similar
4. Reload the page
5. Verify Marital Status is still "Married"

**Expected**: All fields save and persist

#### Step 2.6: Test Step 3 - Income Planning

**Verify**:
- [ ] Income accounts section populated
- [ ] Current income years calculated
- [ ] Desired income years can be set
- [ ] Comfort spectrum fields work
- [ ] Income notes/explanations can be added

#### Step 2.7: Test Step 4 - Estate Planning

**Verify**:
- [ ] Estate plan status fields
- [ ] POA information
- [ ] Beneficiary information
- [ ] Trusted contacts
- [ ] Can add/edit estate information

#### Step 2.8: Test Step 5 - Review & Export

**Verify**:
- [ ] Summary shows all entered data
- [ ] Can see Phase 2 fields in summary
- [ ] "Generate Excel" button works
- [ ] "Generate Word" button works
- [ ] Excel file downloads successfully
- [ ] Word file downloads successfully

**Open Downloaded Files**:
1. Open Excel file
2. Verify data is present across all sheets
3. Open Word file
4. Verify compass content is formatted

#### Step 2.9: Test Edit Existing Compass

**Test editing an already-created compass:**

1. Navigate to compass list: `http://localhost:4200/app/compass/list`
2. Find the compass you just created
3. Click "Edit"
4. Go to Step 2
5. Change a Phase 2 field (e.g., Gender)
6. Save
7. Re-export to Excel
8. Verify updated field in Excel

**Expected**: Changes persist and appear in exports

---

### Scenario 3: Database Verification

**Verify data is actually stored in the database:**

```bash
# Connect to database
docker exec -it evexia-postgres psql -U user -d evexia

# Check if Phase 2 columns exist
\d external_data.households

# Expected columns:
# - marital_status
# - gender
# - referred_by
# - servicing_advisor
# - writing_advisor

# Check if data is being stored
SELECT
    household_id,
    marital_status,
    gender,
    referred_by,
    servicing_advisor,
    writing_advisor,
    primary_phone,
    primary_email
FROM external_data.households
WHERE marital_status IS NOT NULL
LIMIT 5;

# Check compass snapshots
SELECT
    report_id,
    status,
    created_at,
    payload->'household'->>'maritalStatus' as marital_status,
    payload->'household'->>'servicingAdvisor' as servicing_advisor
FROM compass_snapshots
ORDER BY created_at DESC
LIMIT 5;

# Exit psql
\q
```

**Expected**: Phase 2 fields stored in both `households` table and `compass_snapshots.payload`

---

## 🔍 Validation Checklist

### Backend API ✅
- [ ] POST /compass creates compass with all fields
- [ ] GET /compass/{id} returns all fields including Phase 2
- [ ] PATCH /compass/{id} updates Phase 2 fields
- [ ] GET /compass/{id}/excel generates valid Excel
- [ ] GET /compass/{id}/doc generates valid Word
- [ ] Client objects include `email` and `phone`
- [ ] Household includes `contactInfo` object
- [ ] Household includes Phase 2 fields at top level (not nested in contactInfo)

### Frontend UI ✅
- [ ] Step 2 has "Demographics & Advisors" section
- [ ] All 5 Phase 2 fields render correctly
- [ ] Dropdowns have correct options
- [ ] Fields auto-save on change
- [ ] Values persist across page reloads
- [ ] Values appear in final export

### Excel Export ✅
- [ ] Executive Summary sheet includes email
- [ ] Contact information includes phone
- [ ] All sheets generate without errors
- [ ] File is valid Excel 2007+ format
- [ ] Can open in Microsoft Excel/Google Sheets/Numbers

### Data Integrity ✅
- [ ] Phase 2 fields stored in database
- [ ] Fields stored in compass snapshot payload
- [ ] PATCH operations update both database and snapshot
- [ ] No data loss on edit

---

## 🐛 Troubleshooting

### Issue: "Invalid session ID format" Error

**Symptom**: Error when creating/updating compass with activity ID

**Solution**: Already fixed! PATCH endpoints now support both UUID and activity ID lookup.

**Verify Fix**:
```bash
# Should work with activity ID (not just UUID)
curl -X PATCH http://localhost:8000/api/v1/compass/108722 \
  -H "Content-Type: application/json" \
  -d '{"household": {"maritalStatus": "Married"}}'
```

---

### Issue: Phase 2 Fields Not Showing in UI

**Symptom**: Demographics & Advisors section missing in Step 2

**Diagnostic**:
```bash
# Check if frontend container has latest code
docker-compose logs frontend | grep -i "demographics"

# Rebuild frontend container
docker-compose down frontend
docker-compose up -d --build frontend
```

**Verify**:
- Open browser DevTools → Network tab
- Load Step 2
- Check if `new-compass-step-2.html` is being loaded
- Look for "Demographics & Advisors" in HTML response

---

### Issue: Fields Not Saving

**Symptom**: Field values don't persist after reload

**Diagnostic**:
```bash
# Check backend logs for errors
docker-compose logs backend | tail -50

# Check if PATCH request is being sent
# In browser DevTools → Network tab → Look for PATCH to /api/v1/compass/{id}
```

**Common Causes**:
1. Auto-save not triggering (check `markFieldEdited()` is called)
2. Backend not receiving request (check network tab)
3. Database not updating (check logs for SQL errors)

---

### Issue: Excel Export Fails

**Symptom**: 500 error when generating Excel or corrupt file

**Diagnostic**:
```bash
# Check backend logs
docker-compose logs backend | grep -i excel

# Test export directly via API
curl -v http://localhost:8000/api/v1/compass/YOUR_COMPASS_ID/excel \
  -o /tmp/test.xlsx

# Check file size
ls -lh /tmp/test.xlsx
```

**Common Causes**:
1. Missing required fields in compass data
2. Excel service can't access all nested fields
3. Field name mismatch (camelCase vs snake_case)

**Verify Field Access**:
```python
# In excel_export_service.py, add debug logging:
logger.info(f"Compass data keys: {data.keys()}")
logger.info(f"Household keys: {data.get('household', {}).keys()}")
```

---

### Issue: Age Not Showing

**Symptom**: Client age shows as "N/A" in exports or UI

**Explanation**: By design! Age is calculated in the export service, not returned by the API.

**Location**: `excel_export_service.py` lines 65-77 calculate age from DOB

**If you want age in API response**, add to `compass.py`:
```python
from datetime import date

def calculate_age(dob: date) -> int:
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

# In _assemble_clients_payload():
clients.append({
    # ... existing fields ...
    "age": calculate_age(person.dob) if person.dob else None,
    "ageAtRetirement": calculate_age(assumption.dor) if assumption and assumption.dor else None,
})
```

---

## 📝 Test Results Template

**Copy this and fill out as you test:**

```markdown
## Test Results - [Your Name] - [Date]

### Backend API Tests
- [ ] PASS - Create compass:
- [ ] PASS - Get compass with all fields:
- [ ] PASS - PATCH Phase 2 fields:
- [ ] PASS - Excel export:
- [ ] PASS - Word export:

**Issues Found**:
- None / [Describe any issues]

### Frontend UI Tests
- [ ] PASS - Step 2 Demographics section exists:
- [ ] PASS - Marital Status dropdown:
- [ ] PASS - Gender dropdown:
- [ ] PASS - Servicing Advisor input:
- [ ] PASS - Auto-save functionality:
- [ ] PASS - Values persist on reload:

**Issues Found**:
- None / [Describe any issues]

### Export Tests
- [ ] PASS - Excel file generated:
- [ ] PASS - Excel opens successfully:
- [ ] PASS - All sheets populated:
- [ ] PASS - Word file generated:
- [ ] PASS - Word opens successfully:

**Issues Found**:
- None / [Describe any issues]

### Overall Status
- [ ] ✅ Ready for production
- [ ] ⚠️ Minor issues found (not blocking)
- [ ] ❌ Major issues found (blocking)

**Notes**:
[Any additional observations or comments]
```

---

## 🚀 Quick Smoke Test

**If you just want to verify it works (5 minutes):**

```bash
# 1. Start services
docker-compose up -d

# 2. Run automated test script
./test_swagger_alignment.sh

# 3. Test one manual compass creation
curl -X POST http://localhost:8000/api/v1/compass \
  -H "Content-Type: application/json" \
  -d '{"activityId": "108722"}' | jq '.household | {maritalStatus, servicingAdvisor}'

# 4. Test Excel export
COMPASS_ID=$(curl -s -X POST http://localhost:8000/api/v1/compass \
  -H "Content-Type: application/json" \
  -d '{"activityId": "108722"}' | jq -r '.id')

curl -o /tmp/test.xlsx "http://localhost:8000/api/v1/compass/$COMPASS_ID/excel"
open /tmp/test.xlsx

# 5. Test UI
open http://localhost:4200/app/compass/new?activityId=108722
```

**Expected**: All commands succeed, Excel file opens, UI loads

---

## 📚 Reference Documentation

- **API Docs**: http://localhost:8000/docs (Swagger UI)
- **OpenAPI Spec**: http://localhost:8000/openapi.json
- **Alignment Details**: `backend/docs/SWAGGER_ALIGNMENT_COMPLETE.md`
- **Field Mappings**: `backend/docs/COMPASS_API_ROADMAP.md`
- **Database Schema**: `backend/migrations/versions/f8a9b0c1d235_add_phase2_advisor_fields.py`

---

## ✅ Success Criteria

**You can mark testing complete when:**

1. ✅ Automated test script passes all tests
2. ✅ Can create compass via API with activity ID
3. ✅ All Phase 2 fields appear in API response
4. ✅ PATCH updates Phase 2 fields successfully
5. ✅ Excel export generates valid file
6. ✅ Frontend Step 2 shows Demographics section
7. ✅ UI fields auto-save and persist
8. ✅ Exported Excel contains updated data

**Ready to ship when all 8 criteria met!** 🎉
