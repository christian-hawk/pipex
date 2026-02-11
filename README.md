# Tai-Evexia GCP Demo

AI-powered financial planning platform for wealth management advisors. Generates comprehensive "Compass" documents by integrating data from Redtail CRM and Orion portfolio management.

[![Status](https://img.shields.io/badge/status-production--ready-green)]()
[![Migration](https://img.shields.io/badge/migration-complete-blue)]()
[![Python](https://img.shields.io/badge/python-3.11+-blue)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green)]()

---

## 📌 Important

**As of February 2026**: This repository is now the **PRIMARY development environment**. All functionality has been successfully migrated from `tai-evexia`, which is no longer needed for development.

---

## 🚀 Quick Start

```bash
# Clone and start services
cd tai-evexia-gcp-demo
docker-compose up -d

# Check health
curl http://localhost:8000/api/v1/health

# Access API docs
open http://localhost:8000/docs

# View test compass
open http://localhost:4200/compass/7062d9bc-b3ee-478e-b94f-f086731dafb5
```

**Services**:
- Backend API: http://localhost:8000
- Frontend: http://localhost:4200
- PostgreSQL: localhost:5432 (user: `user`, db: `evexia`, password: `apppwd`)

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| **[PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md)** | 📖 Complete project overview, architecture, and reference |
| [MIGRATION_COMPLETE.md](./MIGRATION_COMPLETE.md) | ✅ Migration summary from tai-evexia |
| [REDTAIL_ORION_INTEGRATION.md](./REDTAIL_ORION_INTEGRATION.md) | 🔄 Enhanced fields data flow |
| [CALCULATIONS_VERIFICATION.md](./CALCULATIONS_VERIFICATION.md) | 🧮 Financial calculations reference |
| [LOCAL_TESTING_GUIDE.md](./LOCAL_TESTING_GUIDE.md) | 🧪 Test clients and examples |

**Start here**: [`PROJECT_CONTEXT.md`](./PROJECT_CONTEXT.md) for complete context

---

## 🎯 What is This?

**Compass Documents** are comprehensive financial planning reports generated for client meetings:

- 📊 **Portfolio Analysis** - Account balances, asset allocation, performance
- 🧮 **Financial Calculations** - RMD, tax estimates, retirement projections
- 🤖 **AI Topics** - Generated discussion points for meetings
- 👥 **Client Data** - Demographics, contact info, relationship history
- 📈 **Account Details** - Account types, beneficiaries, qualified status
- 📅 **Meeting Metadata** - Agenda, location, series tracking
- 📑 **Excel Export** - Client-ready presentation format

---

## 🏗️ Architecture

```
Redtail CRM → ┐
              ├→ FastAPI Backend → PostgreSQL → Compass Document
Orion API  → ┘
```

**Tech Stack**:
- **Backend**: FastAPI (Python 3.11), SQLAlchemy, PostgreSQL 16
- **Frontend**: Angular 17
- **Infrastructure**: Docker, Google Cloud Run, AWS Step Functions
- **Integrations**: Redtail CRM, Orion Portfolio Management

---

## 🔑 Key Features

### ✅ Core Features (Working)
- Compass CRUD operations
- Financial calculations (RMD, tax, retirement, net worth, investment growth)
- Excel export with 150+ mapped fields
- Topic generation (template-based)
- Database-backed storage with auto-save
- Enhanced account data (types, beneficiaries)
- Client relationship tracking (client_since, referral_source)
- Meeting metadata (series, agenda, location)

### ⚠️ Requires Configuration
- Redtail API credentials
- Orion API credentials
- AI API keys (OpenAI/Anthropic) for topic generation

---

## 🧪 Test Client

**Peters Household**
Compass ID: `7062d9bc-b3ee-478e-b94f-f086731dafb5`

**Clients**: Garry & Kathy Peters
**Net Worth**: $1,062,570
**Features**: All enhanced fields populated (account types, beneficiaries, meeting metadata)

```bash
# View full compass
curl -s http://localhost:8000/api/v1/compass/7062d9bc-b3ee-478e-b94f-f086731dafb5 | jq .

# Test RMD calculation
curl -X POST http://localhost:8000/api/v1/calculations/rmd \
  -H "Content-Type: application/json" \
  -d '{"client_dob":"1950-05-15","qualified_balance":500000}' | jq .

# List all calculations
curl http://localhost:8000/api/v1/calculations/ | jq '.calculations[].name'
```

---

## 📋 API Endpoints

### Compass
- `POST /api/v1/compass` - Create from activity ID
- `GET /api/v1/compass/{id}` - Retrieve compass
- `GET /api/v1/compass` - List all (with filters)
- `PATCH /api/v1/compass/{id}/fields` - Auto-save updates
- `GET /api/v1/compass/{id}/export/excel` - Download Excel

### Calculations
- `GET /api/v1/calculations/` - List available
- `POST /api/v1/calculations/rmd` - RMD calculation
- `POST /api/v1/calculations/tax` - Tax estimates
- `POST /api/v1/calculations/retirement` - Retirement projections
- `POST /api/v1/calculations/networth` - Net worth
- `POST /api/v1/calculations/investment-growth` - Investment growth

### CRM
- `GET /api/v1/crm/activities/{id}` - Validate Redtail activity
- `GET /api/v1/households` - List households from Redtail

### Topics
- `POST /api/v1/topics/generate` - Generate discussion topics

**Full API Documentation**: http://localhost:8000/docs

---

## 🗄️ Database Schema

**Key Tables** (external_data schema):
- `households` - Household metadata (client_since, referral_source)
- `persons` - Individual clients
- `household_members` - Links persons to households
- `accounts` - Account data (account_type, is_qualified, beneficiaries_text)
- `account_beneficiaries` - Beneficiary relationships (NEW)
- `meetings` - Meeting metadata (meeting_series, agenda, location)
- `compass_snapshots` - Versioned compass documents

**Important**: Database uses suffixed IDs (`household_id`, `person_id`, not just `id`)

---

## 🔧 Development

### Running Locally

```bash
# Start all services
docker-compose up -d

# View logs
docker logs tai-evexia-gcp-backend -f

# Restart backend
docker-compose restart backend

# Access database
docker exec -it tai-evexia-gcp-postgres psql -U user -d evexia

# Stop all
docker-compose down
```

### Database Access

```bash
# Connect to PostgreSQL
docker exec -it tai-evexia-gcp-postgres psql -U user -d evexia

# View tables
\dt external_data.*

# Query households
SELECT household_id, name, client_since, referral_source
FROM external_data.households;

# Query accounts with types
SELECT name, account_type, is_qualified, balance
FROM external_data.accounts;
```

### Environment Variables

Create `.env.secrets` (gitignored):
```bash
# Redtail
REDTAIL_API_KEY=your_key
REDTAIL_USERNAME=your_username
REDTAIL_PASSWORD=your_password

# Orion
ORION_API_KEY=your_key
ORION_BASE_URL=https://api.orion.com

# AI (optional)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
```

---

## 📈 Recent Updates (Feb 2026)

### ✅ Migration Complete
All functionality migrated from `tai-evexia` to `tai-evexia-gcp-demo`. The old repository is no longer needed.

### ✅ Enhanced Fields Added

**Section 2: Account Data**
- Account types (IRA, Roth IRA, 401k, Brokerage)
- Qualified status (tax-advantaged flag)
- Structured beneficiaries with share percentages

**Section 3: Household & Meeting Metadata**
- Client since date
- Referral source
- Meeting series (Annual Review, Quarterly)
- Meeting agenda
- Meeting location

### ✅ Issues Fixed
- CRM activities endpoint (404 → working)
- Calculations discovery endpoint (404 → working)
- Entity resolver updated for all new fields
- Complete data flow from Redtail/Orion → database → compass

---

## 🐛 Troubleshooting

### "404 Not Found" on endpoint
**Fix**: Check router registration in `backend/src/api/v1/router.py`

### "Meeting not found" when creating compass
**Fix**: Populate test data:
```bash
docker exec -i tai-evexia-gcp-postgres psql -U user -d evexia < backend/create_test_data.sql
```

### Containers not healthy
**Fix**: Check logs and restart:
```bash
docker logs tai-evexia-gcp-backend
docker-compose restart backend
```

### Port already allocated
**Fix**: Kill process on port:
```bash
lsof -ti:8000 | xargs kill -9
```

---

## 📞 Support

- **API Documentation**: http://localhost:8000/docs
- **Complete Context**: [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md)
- **Testing Guide**: [LOCAL_TESTING_GUIDE.md](./LOCAL_TESTING_GUIDE.md)

---

## 📝 License

Proprietary - Tai Evexia Wealth Management

---

**Status**: Production-ready, all core features working
**Last Updated**: 2026-02-08
