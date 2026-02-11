# Local Validation Guide

Run the full stack locally before deploying to GCP Cloud Run.

## Prerequisites

- Docker Desktop installed and running
- (Optional) CRM credentials for Redtail/Orion

## Quick Start

### 1. Configure Environment (Optional)

If you want to test CRM integrations, copy and configure credentials:

```bash
cp .env.example .env
# Edit .env and add your Redtail/Orion credentials
```

### 2. Start All Services

```bash
docker-compose up --build
```

This will start:
- **PostgreSQL** on port 5432
- **Backend API** on port 8000
- **Frontend** on port 8080

### 3. Access the Application

- **Frontend**: http://localhost:8080
- **Backend API**: http://localhost:8000/api/v1
- **API Docs**: http://localhost:8000/docs

### 4. Default Login

```
Email: admin@evexia.com
Password: admin123
```

## What's Included

✅ **Backend**:
- FastAPI application
- PostgreSQL database with auto-migrations
- JWT authentication
- Health check endpoint
- Auto-seeded admin user

✅ **Frontend**:
- Angular with SSR
- Production build
- Connected to local backend

✅ **Database**:
- PostgreSQL 16
- Automatic schema creation
- Persistent volumes

## Validation Checklist

Before deploying to GCP, verify:

- [ ] Backend health check: http://localhost:8000/api/v1/health
- [ ] Frontend loads: http://localhost:8080
- [ ] API docs accessible: http://localhost:8000/docs
- [ ] Can login with admin credentials
- [ ] Database persists data (stop/start containers)

## Development Commands

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Restart a service
docker-compose restart backend

# Stop all services
docker-compose down

# Stop and remove volumes (fresh start)
docker-compose down -v

# Rebuild after code changes
docker-compose up --build
```

## Troubleshooting

### Backend won't start
```bash
# Check logs
docker-compose logs backend

# Common fix: restart database
docker-compose restart postgres
```

### Frontend won't connect to backend
- Verify backend is running: http://localhost:8000/api/v1/health
- Check CORS settings in backend

### Database connection errors
```bash
# Reset database completely
docker-compose down -v
docker-compose up -d postgres
# Wait 10 seconds for postgres to initialize
docker-compose up -d backend frontend
```

## Next Steps

Once local validation is successful:
1. Review `deployment/QUICK_START.md` for GCP deployment
2. Configure Cloud SQL (see Cloud SQL Setup section below)
3. Run `./deployment/deploy.sh`

---

## Cloud SQL Setup (Not Yet Implemented)

**STATUS**: ⚠️ The current deployment does NOT include Cloud SQL setup.

The deployment script creates Cloud Run services but uses in-container PostgreSQL, which is NOT recommended for production as data will be lost when containers restart.

### What's Needed for Cloud SQL:

1. **Create Cloud SQL Instance**:
   ```bash
   gcloud sql instances create tai-evexia-db \
       --database-version=POSTGRES_16 \
       --tier=db-f1-micro \
       --region=us-central1
   ```

2. **Create Database**:
   ```bash
   gcloud sql databases create evexia \
       --instance=tai-evexia-db
   ```

3. **Create User**:
   ```bash
   gcloud sql users create evexia-user \
       --instance=tai-evexia-db \
       --password=SECURE_PASSWORD_HERE
   ```

4. **Update Backend Deployment**:
   - Add Cloud SQL connector
   - Update DATABASE_URL environment variable
   - Configure Cloud SQL proxy or private IP

5. **Estimated Cost**: ~$7-15/month for db-f1-micro instance

### Alternative: Managed PostgreSQL

Consider these alternatives for demo/staging:
- **Neon** (free tier available): https://neon.tech
- **Supabase** (free tier available): https://supabase.com
- **Railway** (pay-as-you-go): https://railway.app

For quick demo, you can deploy with the current setup and accept that data will be ephemeral.

---

## Architecture

```
┌─────────────────┐
│   Frontend      │
│   Port 8080     │
│   Angular SSR   │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│   Backend       │
│   Port 8000     │
│   FastAPI       │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│   PostgreSQL    │
│   Port 5432     │
│   Version 16    │
└─────────────────┘
```
