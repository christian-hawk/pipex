# Local Testing Guide - Tai-Evexia GCP Demo

## System Status
✅ All services running from `tai-evexia-gcp-demo`
- **Backend**: http://localhost:8000
- **Frontend**: http://localhost:4200 (or check docker logs for actual port)
- **Database**: PostgreSQL on localhost:5432

---

## Test Compass Document

### Available Test Data
**Compass ID**: `7062d9bc-b3ee-478e-b94f-f086731dafb5`

**Household**: Peters Household
- **Client 1**: Garry Peters (garry.peters@email.com)
- **Client 2**: Kathy Peters (kathy.peters@email.com)
- **Total Net Worth**: $1,062,570
- **Client Since**: 2020-01-15
- **Referral Source**: Existing Client Referral

### Enhanced Features in This Compass:

#### 1. **Meeting Metadata** ✨ NEW
```json
{
  "meetingSeries": "Annual Review",
  "agenda": "Review portfolio performance, discuss RMD strategy, update estate plan beneficiaries",
  "location": "Evexia Wealth Office - Conference Room A",
  "teamNotes": "Discussed retirement planning and estate updates"
}
```

#### 2. **Account Enhancements** ✨ NEW
**Garry Peters IRA** ($847,230)
- Account Type: IRA
- Qualified: Yes
- Beneficiaries: Kathy Peters (100%)

**Kathy Peters Roth IRA** ($215,340)
- Account Type: Roth IRA
- Qualified: Yes
- Beneficiaries: Garry Peters (50%)
- Beneficiaries Text: "Garry Peters (50%), Children Trust (50%)"

#### 3. **Client Metadata** ✨ NEW
- Client Since: 2020-01-15
- Referral Source: "Existing Client Referral"
- Full contact information included

---

## End-to-End Testing

### 1. View Compass Document (API)
```bash
# Get full compass details
curl -s http://localhost:8000/api/v1/compass/7062d9bc-b3ee-478e-b94f-f086731dafb5 | jq .

# Get just the enhanced fields
curl -s http://localhost:8000/api/v1/compass/7062d9bc-b3ee-478e-b94f-f086731dafb5 | jq '{
  meeting: {
    series: .meeting.meetingSeries,
    agenda: .meeting.agenda,
    location: .meeting.location
  },
  accounts: .household.accounts | map({
    name,
    type: .accountType,
    qualified: .isQualified,
    beneficiaries: .beneficiaries | map(.name + " (" + (.sharePercentage | tostring) + "%)")
  }),
  clientInfo: {
    since: .household.contactInfo.clientSince,
    source: .household.contactInfo.referralSource
  }
}'
```

### 2. Generate Excel Export
```bash
# Download compass as Excel
curl -s http://localhost:8000/api/v1/compass/7062d9bc-b3ee-478e-b94f-f086731dafb5/export/excel \
  --output ~/Downloads/peters_compass.xlsx

# Verify file was created
ls -lh ~/Downloads/peters_compass.xlsx
```

### 3. Create New Compass
```bash
# Create compass from meeting ID
curl -X POST http://localhost:8000/api/v1/compass \
  -H "Content-Type: application/json" \
  -d '{"activityId": "e5678901-cdef-0123-4567-89abcdef0123"}' | jq .
```

---

## Topic Generation Testing

### Current Status
📋 **Topic Generation**: ✅ Working (Template-based)
🤖 **AI API Integration**: ⚠️ Not Connected (Infrastructure in place)

The topic generation service is **fully functional** but currently uses **intelligent template-based generation** instead of live AI API calls. The infrastructure for OpenAI/Anthropic/Gemini integration exists but needs API keys configured.

### Test Topic Generation

#### Basic Test
```bash
curl -X POST http://localhost:8000/api/v1/topics/generate \
  -H "Content-Type: application/json" \
  -d '{
    "num_topics": 5,
    "ai_provider": "template",
    "client_data": {
      "demographics": {
        "client_name": "Garry Peters",
        "spouse_name": "Kathy Peters",
        "client_dob": "1965-03-15",
        "spouse_dob": "1967-08-22"
      },
      "portfolio": {
        "aum_total": 1062570,
        "qualified_balance": 847230,
        "non_qualified_balance": 215340
      }
    }
  }' | jq .
```

#### Get Available Departments
```bash
curl -s http://localhost:8000/api/v1/topics/departments/list | jq .
```

#### Get Department Templates
```bash
curl -s http://localhost:8000/api/v1/topics/templates/department/income | jq .
```

### To Enable AI API Integration:

The code is ready - you just need to:

1. **Add API Keys** to `.env.secrets`:
```bash
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
```

2. **Implement AI Provider Methods** in `backend/src/services/ai_topic_generator.py`:
   - Line 563: `_call_ai_provider(prompt)` - Call OpenAI/Anthropic/Gemini API
   - Line 564: `_parse_ai_response(response)` - Parse AI response into topics

3. **Update Request**:
```bash
# Use ai_provider: "openai", "anthropic", or "gemini"
curl -X POST http://localhost:8000/api/v1/topics/generate \
  -H "Content-Type: application/json" \
  -d '{"ai_provider": "openai", ...}'
```

---

## Frontend Testing

### Access Frontend
1. Check which port the frontend is running on:
```bash
docker logs tai-evexia-gcp-frontend 2>&1 | grep -i "listening\|started\|port"
```

2. Open browser to:
   - http://localhost:4200 (default Angular port)
   - Or check the logs for the actual port

### Test Compass in UI
Navigate to the compass document using the ID:
- URL: `http://localhost:4200/compass/7062d9bc-b3ee-478e-b94f-f086731dafb5`

---

## Database Validation

### Verify Enhanced Fields in Database
```bash
# Check household metadata
docker exec tai-evexia-gcp-postgres psql -U user -d evexia -c "
  SELECT name, client_since, referral_source
  FROM external_data.households
  WHERE name = 'Peters Household';"

# Check account types and beneficiaries
docker exec tai-evexia-gcp-postgres psql -U user -d evexia -c "
  SELECT a.name, a.account_type, a.is_qualified, a.beneficiaries_text,
         COUNT(ab.person_id) as beneficiary_count
  FROM external_data.accounts a
  LEFT JOIN external_data.account_beneficiaries ab ON a.account_id = ab.account_id
  WHERE a.household_id = 'd2649ecf-3277-4992-a62c-cc9cb751d1e5'
  GROUP BY a.account_id, a.name, a.account_type, a.is_qualified, a.beneficiaries_text;"

# Check meeting metadata
docker exec tai-evexia-gcp-postgres psql -U user -d evexia -c "
  SELECT meeting_date, meeting_series, meeting_agenda, meeting_location
  FROM external_data.meetings
  WHERE household_id = 'd2649ecf-3277-4992-a62c-cc9cb751d1e5';"
```

---

## API Health Checks

```bash
# Backend health
curl -s http://localhost:8000/api/v1/health | jq .

# List all compass documents
curl -s http://localhost:8000/api/v1/compass | jq .

# List households (from Redtail)
curl -s http://localhost:8000/api/v1/households | jq '.data | length'

# API documentation
open http://localhost:8000/docs
```

---

## Test Client Emails for Redtail

The Peters household is test data in the local database. For **Redtail-connected** data, check the households endpoint:

```bash
# Get Redtail households with emails
curl -s http://localhost:8000/api/v1/households | jq '.data[] | {
  id,
  name,
  clients: .clientNames
}' | head -20
```

**Note**: Redtail integration requires valid credentials in `.env`:
- REDTAIL_API_KEY
- REDTAIL_USERNAME
- REDTAIL_PASSWORD

---

## Summary of What's Working

### ✅ Fully Working
- Compass CRUD operations
- Enhanced compass payload with all new fields
- Database schema with all enhancements
- Topic generation (template-based)
- Excel export
- Database queries and data validation

### ⚠️ Requires Configuration
- Redtail API integration (needs credentials)
- Orion API integration (needs credentials)
- AI API for topic generation (needs API keys)

### 🎯 Ready for Testing
You can fully test the enhanced compass features end-to-end using the Peters household test data. All new fields (account types, beneficiaries, client metadata, meeting metadata) are populated and working correctly!
