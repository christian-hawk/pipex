# GCP Cloud Run Deployment Analysis

**Date**: February 9, 2026
**Target**: Google Cloud Platform - Cloud Run
**Purpose**: Demo deployment without AWS dependencies

---

## 🎯 Executive Summary

**Good News**: Your "Step Functions" dependency is **NOT** a blocker!

The current implementation:
- ✅ Already runs Lambda handlers as **regular Python functions** (not AWS Step Functions service)
- ✅ Orchestration is done in **FastAPI with asyncio** (cloud-agnostic)
- ✅ Only AWS dependency: **boto3** for Secrets Manager (easily replaced)
- ✅ Ready for Cloud Run with minimal changes

**Verdict**: You can deploy to GCP Cloud Run with only **secrets management changes** required.

---

## 📊 Current Architecture Analysis

### What "Step Functions" Actually Are

Your codebase has **misleading naming** - it's not using AWS Step Functions service:

```python
# backend/src/api/v1/compass_stepfunctions.py
async def run_step_functions_locally(execution_id: str, request: CompassRequest):
    """Run the Step Functions flow locally by calling Lambda handlers directly"""

    # Step 1 & 2: Extract in parallel (using asyncio, not AWS Step Functions!)
    redtail_result, orion_result = await asyncio.gather(
        asyncio.to_thread(redtail_handler, redtail_event, context),
        asyncio.to_thread(orion_handler, orion_event, context),
    )

    # Step 3: Consolidate (just a function call)
    consolidate_result = consolidate_handler(consolidate_event, context)

    # Step 4: Calculate RMD (just another function call)
    rmd_result = rmd_handler(rmd_event, context)
```

**What it actually is**:
- ✅ Regular Python functions (Lambda handlers)
- ✅ Orchestrated with FastAPI + asyncio
- ✅ No AWS Step Functions service dependency
- ✅ Already cloud-agnostic (except secrets)

### Current Data Flow

```
User Request (FastAPI)
    ↓
compass_stepfunctions.py (orchestrator)
    ↓
┌─────────────────────────────────┐
│ Step 1-2: Parallel Extraction   │
│  - extract_redtail (boto3)      │  ← AWS Secrets Manager
│  - extract_orion (boto3)        │  ← AWS Secrets Manager
└─────────────────────────────────┘
    ↓
┌─────────────────────────────────┐
│ Step 3: Consolidate Data        │
│  - consolidate_data (pure Python)│
└─────────────────────────────────┘
    ↓
┌─────────────────────────────────┐
│ Step 4: Calculate RMD           │
│  - calculate_rmd (pure Python)  │
└─────────────────────────────────┘
    ↓
entity_resolver.py (persist to PostgreSQL)
    ↓
Response to User
```

### AWS Dependencies Found

**Only 1 AWS dependency**:

1. **boto3** for AWS Secrets Manager
   - Used in: `extract_redtail/handler.py`, `extract_orion/handler.py`
   - Purpose: Fetch API credentials for Redtail and Orion
   - Lines:
     ```python
     secrets_client = boto3.client('secretsmanager')
     secret = secrets_client.get_secret_value(SecretId='redtail-prod')
     ```

**That's it!** No other AWS services used.

---

## 🔄 GCP Migration Options

### Option 1: **Replace AWS Secrets with GCP Secret Manager** (Recommended)

**Effort**: 2-4 hours
**Best for**: Production-ready deployment

**Changes needed**:
1. Replace `boto3` with `google-cloud-secret-manager`
2. Update credential fetching in Lambda handlers
3. Store secrets in GCP Secret Manager
4. Update requirements.txt

**Benefits**:
- ✅ Cloud-native GCP solution
- ✅ Secure credential management
- ✅ No boto3 dependency
- ✅ IAM integration with Cloud Run
- ✅ Scales automatically

**Implementation**:

```python
# Before (AWS)
import boto3
secrets_client = boto3.client('secretsmanager')
secret = secrets_client.get_secret_value(SecretId='redtail-prod')
credentials = json.loads(secret['SecretString'])

# After (GCP)
from google.cloud import secretmanager
client = secretmanager.SecretManagerServiceClient()
name = f"projects/{PROJECT_ID}/secrets/redtail-prod/versions/latest"
response = client.access_secret_version(request={"name": name})
credentials = json.loads(response.payload.data.decode('UTF-8'))
```

**GCP Setup**:
```bash
# Create secrets
gcloud secrets create redtail-prod --data-file=redtail-credentials.json
gcloud secrets create orion-prod --data-file=orion-credentials.json

# Grant Cloud Run access
gcloud secrets add-iam-policy-binding redtail-prod \
    --member="serviceAccount:SERVICE_ACCOUNT@PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/secretmanager.secretAccessor"
```

---

### Option 2: **Use Environment Variables** (Quickest for Demo)

**Effort**: 30 minutes
**Best for**: Demo/POC deployment

**Changes needed**:
1. Remove boto3 calls
2. Read from environment variables
3. Set secrets in Cloud Run environment

**Benefits**:
- ✅ Fastest to implement
- ✅ No GCP setup required
- ✅ Works immediately
- ⚠️ Less secure (secrets in env vars)
- ⚠️ Not production-ready

**Implementation**:

```python
# Replace boto3 calls with:
import os
import json

credentials = {
    'api_key': os.environ.get('REDTAIL_API_KEY'),
    'username': os.environ.get('REDTAIL_USERNAME'),
    'password': os.environ.get('REDTAIL_PASSWORD')
}
```

**Cloud Run Deployment**:
```bash
gcloud run deploy tai-evexia-backend \
    --image gcr.io/PROJECT_ID/tai-evexia-backend \
    --set-env-vars "REDTAIL_API_KEY=xxx,REDTAIL_USERNAME=yyy" \
    --set-secrets "REDTAIL_PASSWORD=redtail-password:latest"
```

---

### Option 3: **Keep boto3 + Use Workload Identity** (Hybrid)

**Effort**: 4-6 hours
**Best for**: Multi-cloud deployments

**Changes needed**:
1. Keep boto3 code as-is
2. Configure Workload Identity to access AWS from GCP
3. Set up cross-cloud IAM

**Benefits**:
- ✅ No code changes
- ✅ Can access AWS and GCP resources
- ⚠️ Complex setup
- ⚠️ Cross-cloud latency

**Not recommended for this use case** - unnecessary complexity.

---

## 🚀 Cloud Run Deployment Strategy

### Architecture

```
Internet
    ↓
Cloud Load Balancer (optional)
    ↓
Cloud Run (tai-evexia-backend)
├── FastAPI application
├── Compass endpoints
├── Authentication
└── Step function handlers (Python)
    ↓
Cloud SQL (PostgreSQL)
    ↓
External APIs (Redtail, Orion)
```

### Service Configuration

**Backend Service (Cloud Run)**:
```yaml
Service: tai-evexia-backend
Region: us-central1
CPU: 2
Memory: 2Gi
Min instances: 0 (demo) or 1 (prod)
Max instances: 10
Concurrency: 80
Timeout: 300s (5 min for long compass generation)
```

**Frontend Service (Cloud Run)**:
```yaml
Service: tai-evexia-frontend
Region: us-central1
CPU: 1
Memory: 512Mi
Min instances: 0
Max instances: 5
Concurrency: 80
```

**Database (Cloud SQL)**:
```yaml
Database: PostgreSQL 15
Instance: db-f1-micro (demo) or db-n1-standard-1 (prod)
Storage: 10GB SSD
Backups: Automated daily
High Availability: No (demo) or Yes (prod)
```

---

## 📦 Required Changes for GCP

### 1. Secrets Management (Choose Option 1 or 2 above)

**Files to modify**:
- `backend/step-functions/functions/extract_redtail/handler.py`
- `backend/step-functions/functions/extract_orion/handler.py`

**Lines to change**: ~10 lines per file (boto3 calls)

---

### 2. Dependencies

**Update `backend/requirements.txt`**:

```diff
# For Option 1 (GCP Secret Manager):
- boto3>=1.35.0,<2.0.0
+ google-cloud-secret-manager>=2.16.0,<3.0.0

# For Option 2 (Environment Variables):
- boto3>=1.35.0,<2.0.0
# (no replacement needed)
```

---

### 3. Database Connection

**Update `docker-compose.yml` and Cloud Run config**:

```python
# backend/src/config/database.py
# Current: Uses DATABASE_URL from environment

# For Cloud Run + Cloud SQL:
# Option A: Unix socket (recommended)
DATABASE_URL = "postgresql+psycopg2://user:pass@/dbname?host=/cloudsql/PROJECT:REGION:INSTANCE"

# Option B: TCP with Cloud SQL Proxy
DATABASE_URL = "postgresql://user:pass@localhost:5432/dbname"  # proxy runs as sidecar
```

---

### 4. Dockerfile for Cloud Run

**Create `backend/Dockerfile.cloudrun`**:

```dockerfile
FROM python:3.13-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        gcc \
        libpq-dev \
        curl && \
    rm -rf /var/lib/apt/lists/*

# Install Cloud SQL Proxy (if using TCP connection)
# RUN curl -o /cloud-sql-proxy https://storage.googleapis.com/cloud-sql-connectors/cloud-sql-proxy/v2.8.2/cloud-sql-proxy.linux.amd64
# RUN chmod +x /cloud-sql-proxy

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Set environment
ENV PYTHONPATH=/app
ENV PORT=8080

# Cloud Run expects PORT env var
EXPOSE 8080

# Start uvicorn
CMD exec uvicorn src.main:app --host 0.0.0.0 --port ${PORT} --workers 1
```

**Key differences from dev Dockerfile**:
- ✅ Uses PORT env var (Cloud Run requirement)
- ✅ Single worker (Cloud Run handles scaling)
- ✅ Exec form CMD (proper signal handling)
- ✅ Optional Cloud SQL Proxy
- ✅ Production optimizations

---

### 5. Frontend Dockerfile

**Create `app/Dockerfile.cloudrun`**:

```dockerfile
FROM node:20-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build:ssr

FROM node:20-alpine

WORKDIR /app
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/package*.json ./

ENV PORT=8080
EXPOSE 8080

CMD ["node", "dist/server/server.mjs"]
```

---

## 🛠️ Deployment Steps

### Prerequisites

```bash
# Install gcloud CLI
# https://cloud.google.com/sdk/docs/install

# Authenticate
gcloud auth login

# Set project
gcloud config set project YOUR_PROJECT_ID

# Enable required APIs
gcloud services enable \
    run.googleapis.com \
    sqladmin.googleapis.com \
    secretmanager.googleapis.com \
    artifactregistry.googleapis.com
```

---

### Step 1: Create Cloud SQL Instance

```bash
# Create PostgreSQL instance
gcloud sql instances create tai-evexia-db \
    --database-version=POSTGRES_15 \
    --tier=db-f1-micro \
    --region=us-central1 \
    --root-password=CHANGE_ME

# Create database
gcloud sql databases create evexia --instance=tai-evexia-db

# Create user
gcloud sql users create evexia_user \
    --instance=tai-evexia-db \
    --password=CHANGE_ME
```

---

### Step 2: Store Secrets (Option 1)

```bash
# Create secrets
echo '{"api_key":"xxx","username":"yyy","password":"zzz"}' | \
    gcloud secrets create redtail-prod --data-file=-

echo '{"client_id":"xxx","client_secret":"yyy"}' | \
    gcloud secrets create orion-prod --data-file=-

# JWT secret
echo 'your-secret-key-here' | \
    gcloud secrets create jwt-secret --data-file=-
```

---

### Step 3: Build and Push Images

```bash
# Build backend
docker build -t gcr.io/YOUR_PROJECT_ID/tai-evexia-backend:latest \
    -f backend/Dockerfile.cloudrun backend/

# Build frontend
docker build -t gcr.io/YOUR_PROJECT_ID/tai-evexia-frontend:latest \
    -f app/Dockerfile.cloudrun app/

# Push to Google Container Registry
docker push gcr.io/YOUR_PROJECT_ID/tai-evexia-backend:latest
docker push gcr.io/YOUR_PROJECT_ID/tai-evexia-frontend:latest
```

---

### Step 4: Deploy Backend to Cloud Run

```bash
gcloud run deploy tai-evexia-backend \
    --image gcr.io/YOUR_PROJECT_ID/tai-evexia-backend:latest \
    --region us-central1 \
    --platform managed \
    --allow-unauthenticated \
    --memory 2Gi \
    --cpu 2 \
    --timeout 300 \
    --max-instances 10 \
    --set-env-vars "ENVIRONMENT=production,DATABASE_URL=postgresql://evexia_user:PASSWORD@/evexia?host=/cloudsql/PROJECT:REGION:tai-evexia-db" \
    --set-secrets "JWT_SECRET_KEY=jwt-secret:latest,REDTAIL_CREDENTIALS=redtail-prod:latest,ORION_CREDENTIALS=orion-prod:latest" \
    --add-cloudsql-instances PROJECT:REGION:tai-evexia-db

# Get URL
gcloud run services describe tai-evexia-backend \
    --region us-central1 \
    --format 'value(status.url)'
```

---

### Step 5: Deploy Frontend to Cloud Run

```bash
# Get backend URL first
BACKEND_URL=$(gcloud run services describe tai-evexia-backend \
    --region us-central1 \
    --format 'value(status.url)')

gcloud run deploy tai-evexia-frontend \
    --image gcr.io/YOUR_PROJECT_ID/tai-evexia-frontend:latest \
    --region us-central1 \
    --platform managed \
    --allow-unauthenticated \
    --memory 512Mi \
    --cpu 1 \
    --set-env-vars "API_URL=${BACKEND_URL}/api/v1"

# Get URL
gcloud run services describe tai-evexia-frontend \
    --region us-central1 \
    --format 'value(status.url)'
```

---

### Step 6: Run Database Migrations

```bash
# Connect to Cloud SQL and run migrations
gcloud sql connect tai-evexia-db --user=evexia_user

# Or run migrations from Cloud Run
gcloud run jobs create run-migrations \
    --image gcr.io/YOUR_PROJECT_ID/tai-evexia-backend:latest \
    --set-env-vars "DATABASE_URL=..." \
    --add-cloudsql-instances PROJECT:REGION:tai-evexia-db \
    --command "alembic,upgrade,head" \
    --region us-central1

gcloud run jobs execute run-migrations --region us-central1
```

---

## 💰 Cost Estimate (Demo)

**Monthly costs** (US Central region):

| Service | Configuration | Est. Cost |
|---------|--------------|-----------|
| Cloud Run - Backend | 2 vCPU, 2GB RAM, 100 requests/day | $5-10 |
| Cloud Run - Frontend | 1 vCPU, 512MB RAM, 100 requests/day | $2-5 |
| Cloud SQL | db-f1-micro, 10GB storage | $15-20 |
| Secret Manager | 10 secrets, 1000 accesses/month | $0.06 |
| Container Registry | 2 images, < 1GB | $0.10 |
| **Total** | | **~$25-35/month** |

**Cost optimizations**:
- Use min-instances=0 for demo (cold starts OK)
- Use smallest Cloud SQL tier
- Delete when not in use

**Production estimate**: $200-400/month with:
- Higher Cloud SQL tier (db-n1-standard-1)
- Min instances = 1 (no cold starts)
- Larger storage
- Load balancer
- Backups

---

## 🔒 Security Considerations

### For Demo Deployment

✅ **Implement**:
- Use GCP Secret Manager for credentials
- Enable Cloud Run authentication (optional for demo)
- Use Cloud SQL private IP (if VPC configured)
- Set CORS properly in FastAPI

⚠️ **Can Skip** (demo only):
- Cloud Armor (WAF)
- VPC Service Controls
- DDoS protection
- Cloud CDN

### For Production

🚨 **Must Implement**:
- Cloud Armor with WAF rules
- Identity-Aware Proxy (IAP) for admin access
- VPC with private services
- Cloud Load Balancer with SSL
- Cloud SQL SSL connections
- Audit logging
- Monitoring & alerting
- Automated backups
- Disaster recovery plan

---

## 🎯 Recommended Approach for Demo

### Quick Win: Option 2 (Environment Variables)

**Timeline**: 1-2 hours

1. **Modify Lambda handlers** (30 min)
   - Replace boto3 calls with os.environ
   - Test locally

2. **Create Dockerfiles** (30 min)
   - Use provided examples above
   - Test locally with Docker

3. **Deploy to GCP** (30 min)
   - Create Cloud SQL instance
   - Build and push images
   - Deploy to Cloud Run
   - Set environment variables

4. **Test** (30 min)
   - Verify health endpoints
   - Test compass creation
   - Test Excel export

### Benefits
- ✅ Fastest path to demo
- ✅ Minimal code changes
- ✅ Can iterate quickly
- ✅ Easy to show stakeholders

### Upgrade Path
- Phase 2: Migrate to GCP Secret Manager (production)
- Phase 3: Add monitoring and alerts
- Phase 4: Multi-region deployment

---

## 🐛 Common Issues & Solutions

### Issue 1: Cold Starts

**Problem**: First request takes 10-30 seconds

**Solution**:
```bash
# Set min-instances=1 (costs ~$10/month more)
gcloud run services update tai-evexia-backend \
    --min-instances 1 \
    --region us-central1
```

### Issue 2: Database Connection Errors

**Problem**: Can't connect to Cloud SQL

**Solution**:
```bash
# Verify Cloud SQL connection is configured
gcloud run services describe tai-evexia-backend \
    --region us-central1 \
    --format 'value(spec.template.spec.containers[0].resources.limits)'

# Check if Cloud SQL instance name is correct
# Format: PROJECT:REGION:INSTANCE
```

### Issue 3: Secrets Not Loading

**Problem**: Application can't access secrets

**Solution**:
```bash
# Grant Cloud Run service account access
PROJECT_NUMBER=$(gcloud projects describe YOUR_PROJECT_ID --format='value(projectNumber)')
SERVICE_ACCOUNT="${PROJECT_NUMBER}-compute@developer.gserviceaccount.com"

gcloud secrets add-iam-policy-binding redtail-prod \
    --member="serviceAccount:${SERVICE_ACCOUNT}" \
    --role="roles/secretmanager.secretAccessor"
```

### Issue 4: CORS Errors

**Problem**: Frontend can't call backend

**Solution**:
```python
# backend/src/main.py
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://tai-evexia-frontend-xxx.run.app",  # Your frontend URL
        "http://localhost:4200"  # For local dev
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 📊 GCP Alternatives Comparison

### For Orchestration (If Needed in Future)

| Service | Use Case | Complexity | Cost |
|---------|----------|------------|------|
| **Current (FastAPI + asyncio)** | Simple pipelines | Low | Free |
| **Cloud Workflows** | Complex workflows, retry logic | Medium | $0.01/1000 steps |
| **Cloud Tasks** | Background jobs, queues | Low | $0.40/million operations |
| **Cloud Composer (Airflow)** | Complex DAGs, scheduling | High | $250+/month |
| **Cloud Functions** | Event-driven, serverless | Low | $0.40/million invocations |

**Recommendation**: **Stick with current FastAPI approach**
- ✅ Already works
- ✅ No additional cost
- ✅ Easy to debug
- ✅ Cloud-agnostic
- ⚠️ Consider Cloud Tasks for background jobs if needed

---

## ✅ Summary

### What You Need to Do

**Minimal changes for demo**:
1. ✅ Replace boto3 calls with environment variables (2 files, ~20 lines)
2. ✅ Create Cloud Run Dockerfiles (2 files)
3. ✅ Deploy to GCP (5 gcloud commands)
4. ✅ Test

**Time estimate**: 2-4 hours

**Cost**: ~$30/month for demo

### What You DON'T Need to Do

❌ Rewrite Step Functions logic
❌ Learn GCP Workflows
❌ Migrate to Cloud Composer
❌ Change orchestration code
❌ Refactor application architecture

### The "Step Functions" Misnomer

Your codebase is **already cloud-agnostic**! The naming is misleading:
- "Step Functions" folder → Should be "data_pipeline" or "extractors"
- "Lambda handlers" → Are just regular Python functions
- "AWS orchestration" → Is actually FastAPI + asyncio

**Bottom line**: You're 90% ready for GCP deployment. Just swap secrets management.

---

## 📞 Next Steps

**I recommend**:

1. **Quick Demo** (Option 2 - Environment Variables)
   - 2-4 hours to deploy
   - Show stakeholders working system on GCP
   - Gather feedback

2. **Iterate** based on feedback
   - Add GCP Secret Manager (Option 1)
   - Add monitoring
   - Optimize performance

3. **Production-ize** when ready
   - VPC configuration
   - Security hardening
   - Multi-region
   - CI/CD pipeline

**Ready to proceed?** I can help you:
- Create the modified Lambda handlers
- Write the Dockerfiles
- Generate deployment scripts
- Create infrastructure-as-code (Terraform)

Let me know which approach you prefer!
