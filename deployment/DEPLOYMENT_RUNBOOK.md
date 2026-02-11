# Deployment Runbook - tai-evexia GCP Demo

**Project**: evexia-wealth
**Region**: us-central1
**Last Updated**: 2026-02-09

This runbook documents the step-by-step deployment process for frequent deployments during demo preparation.

---

## Prerequisites

### 1. Environment Setup

```bash
export GCP_PROJECT_ID="evexia-wealth"
export GCP_REGION="us-central1"
```

### 2. Verify Tools

```bash
# Check gcloud is authenticated
gcloud auth list

# Check current project
gcloud config get-value project

# Set project if needed
gcloud config set project evexia-wealth

# Verify Docker is running
docker ps
```

---

## Stage 1: Cloud SQL Setup (First Time Only)

**Time**: ~8-10 minutes
**Cost**: ~$0.55/day

### Step 1.1: Deploy Cloud SQL

```bash
cd /Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo

./deployment/deploy-full.sh --cloudsql-only
```

**Expected Output**:
```
[INFO] Creating Cloud SQL instance: tai-evexia-db
[INFO] Creating instance (this takes 5-10 minutes)...
[SUCCESS] Cloud SQL instance created
[SUCCESS] Public access configured
[SUCCESS] Database evexia created
[SUCCESS] User evexia_user created
[SUCCESS] Connection details saved to /tmp/cloudsql_details.txt
```

### Step 1.2: Save Database Connection Details

```bash
# View connection details
cat /tmp/cloudsql_details.txt

# Save password for later use
export DB_PASSWORD=$(grep "Password:" /tmp/cloudsql_details.txt | awk '{print $2}')

# Save DATABASE_URL
export DATABASE_URL=$(grep "DATABASE_URL=" /tmp/cloudsql_details.txt | grep "postgresql" | head -1)
```

### Step 1.3: Test Database Connection

```bash
# Get public IP
DB_IP=$(gcloud sql instances describe tai-evexia-db \
    --format='value(ipAddresses[0].ipAddress)')

echo "Database IP: $DB_IP"

# Test connection (requires psql client)
psql "postgresql://evexia_user:${DB_PASSWORD}@${DB_IP}:5432/evexia" -c "SELECT version();"
```

**Expected**: PostgreSQL version output

---

## Stage 2: Build and Push Docker Images

**Time**: ~3-5 minutes

### Step 2.1: Build Images Locally

```bash
cd /Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo

# Configure Docker for GCR
gcloud auth configure-docker --quiet

# Build backend
cd backend
docker build --platform linux/amd64 \
    -t gcr.io/evexia-wealth/tai-evexia-backend:latest .

# Build frontend
cd ../frontend
docker build --platform linux/amd64 \
    -t gcr.io/evexia-wealth/tai-evexia-frontend:latest .
```

### Step 2.2: Push to GCR

```bash
# Push backend
docker push gcr.io/evexia-wealth/tai-evexia-backend:latest

# Push frontend
docker push gcr.io/evexia-wealth/tai-evexia-frontend:latest
```

**Expected**: Upload progress bars, then "latest: digest: sha256:..." for each

---

## Stage 3: Deploy to Cloud Run

**Time**: ~2-3 minutes

### Step 3.1: Create .env for Deployment

```bash
# Create deployment environment file
cat > /tmp/deployment.env <<EOF
# Database
DATABASE_URL=${DATABASE_URL}

# Auth
JWT_SECRET_KEY=$(openssl rand -base64 32)
ADMIN_DEFAULT_PASSWORD=admin123

# CORS (allow all for demo)
CORS_ORIGINS=*

# Redtail CRM
REDTAIL_API_KEY=62888bde-f4db-49b4-92f4-f3c739e5f646
REDTAIL_USERNAME=TeammateAI
REDTAIL_PASSWORD=TeammateAI#2025
REDTAIL_USER_TOKEN=643F8365-A2B8-4952-B4A7-FDF916DCA624
EOF

# Display (without showing passwords)
echo "Created /tmp/deployment.env"
```

### Step 3.2: Deploy Backend

```bash
# Load environment variables
source /tmp/deployment.env

# Deploy backend
gcloud run deploy tai-evexia-backend \
    --image gcr.io/evexia-wealth/tai-evexia-backend:latest \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --memory 2Gi \
    --cpu 2 \
    --timeout 300 \
    --max-instances 10 \
    --min-instances 0 \
    --port 8080 \
    --set-env-vars "ENV=production,ENVIRONMENT=production,PORT=8080,DATABASE_URL=${DATABASE_URL},JWT_SECRET_KEY=${JWT_SECRET_KEY},ADMIN_DEFAULT_PASSWORD=${ADMIN_DEFAULT_PASSWORD},CORS_ORIGINS=*,REDTAIL_API_KEY=${REDTAIL_API_KEY},REDTAIL_USERNAME=${REDTAIL_USERNAME},REDTAIL_PASSWORD=${REDTAIL_PASSWORD},REDTAIL_USER_TOKEN=${REDTAIL_USER_TOKEN}"

# Get backend URL
BACKEND_URL=$(gcloud run services describe tai-evexia-backend \
    --region us-central1 \
    --format 'value(status.url)')

echo "Backend URL: $BACKEND_URL"
```

### Step 3.3: Deploy Frontend

```bash
# Deploy frontend with backend URL
gcloud run deploy tai-evexia-frontend \
    --image gcr.io/evexia-wealth/tai-evexia-frontend:latest \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --memory 512Mi \
    --cpu 1 \
    --timeout 60 \
    --max-instances 5 \
    --min-instances 0 \
    --port 8080 \
    --set-env-vars "API_URL=${BACKEND_URL}/api/v1"

# Get frontend URL
FRONTEND_URL=$(gcloud run services describe tai-evexia-frontend \
    --region us-central1 \
    --format 'value(status.url)')

echo "Frontend URL: $FRONTEND_URL"
```

### Step 3.4: Verify Deployment

```bash
# Test backend health
curl -s "${BACKEND_URL}/api/v1/health"

# Expected: {"status":"healthy","version":"0.1.0","timestamp":"..."}

# Test frontend
curl -s "${FRONTEND_URL}" | head -20

# Expected: HTML with <title>Evexia</title>
```

---

## Stage 4: Quick Redeployment (After Code Changes)

**Time**: ~5-7 minutes total

When you make code changes and need to redeploy:

### Option A: Redeploy Everything

```bash
cd /Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo

# Pull latest code
git pull origin main

# Run full deployment (skips Cloud SQL if exists)
./deployment/deploy-full.sh --with-cloudsql
```

### Option B: Redeploy Only Backend

```bash
# Build and push backend
cd backend
docker build --platform linux/amd64 -t gcr.io/evexia-wealth/tai-evexia-backend:latest .
docker push gcr.io/evexia-wealth/tai-evexia-backend:latest

# Update Cloud Run service
gcloud run deploy tai-evexia-backend \
    --image gcr.io/evexia-wealth/tai-evexia-backend:latest \
    --region us-central1 \
    --platform managed
```

### Option C: Redeploy Only Frontend

```bash
# Build and push frontend
cd frontend
docker build --platform linux/amd64 -t gcr.io/evexia-wealth/tai-evexia-frontend:latest .
docker push gcr.io/evexia-wealth/tai-evexia-frontend:latest

# Update Cloud Run service
gcloud run deploy tai-evexia-frontend \
    --image gcr.io/evexia-wealth/tai-evexia-frontend:latest \
    --region us-central1 \
    --platform managed
```

---

## Troubleshooting

### Issue: Cloud SQL Connection Timeout

**Symptoms**: Backend logs show "connection timeout" or "can't connect to database"

**Fix**:
```bash
# Check instance is running
gcloud sql instances describe tai-evexia-db --format='value(state)'
# Should show: RUNNABLE

# Check authorized networks
gcloud sql instances describe tai-evexia-db \
    --format='value(settings.ipConfiguration.authorizedNetworks)'
# Should show: 0.0.0.0/0

# Verify DATABASE_URL is correct
gcloud run services describe tai-evexia-backend \
    --region us-central1 \
    --format='value(spec.template.spec.containers[0].env)' | grep DATABASE_URL
```

### Issue: CORS Errors in Production

**Symptoms**: Frontend shows "CORS policy" errors when calling backend

**Fix**:
```bash
# Check CORS_ORIGINS is set to * or includes frontend URL
gcloud run services describe tai-evexia-backend \
    --region us-central1 \
    --format='value(spec.template.spec.containers[0].env)' | grep CORS

# Update if needed
gcloud run services update tai-evexia-backend \
    --region us-central1 \
    --update-env-vars CORS_ORIGINS=*
```

### Issue: 500 Errors on Backend

**Symptoms**: API requests return 500 Internal Server Error

**Fix**:
```bash
# Check logs
gcloud run services logs read tai-evexia-backend \
    --region us-central1 \
    --limit 50

# Common issues:
# 1. Missing environment variables (Redtail credentials)
# 2. Database connection issues
# 3. Migration failures
```

### Issue: Build Fails Locally

**Symptoms**: Docker build fails with "no space left" or memory errors

**Fix**:
```bash
# Clean up Docker
docker system prune -a --volumes

# For memory issues, close other applications or increase Docker memory limit
# Docker Desktop > Settings > Resources > Memory
```

### Issue: Frontend Shows Wrong Backend URL

**Symptoms**: Frontend makes requests to localhost instead of Cloud Run backend

**Fix**:
```bash
# Update frontend with correct backend URL
BACKEND_URL=$(gcloud run services describe tai-evexia-backend \
    --region us-central1 \
    --format 'value(status.url)')

gcloud run services update tai-evexia-frontend \
    --region us-central1 \
    --update-env-vars "API_URL=${BACKEND_URL}/api/v1"
```

---

## Cleanup (After Demo)

### Delete Everything

```bash
# Delete Cloud Run services
gcloud run services delete tai-evexia-backend --region us-central1 --quiet
gcloud run services delete tai-evexia-frontend --region us-central1 --quiet

# Delete Cloud SQL instance (WARNING: Deletes all data)
gcloud sql instances delete tai-evexia-db --quiet

# Delete Docker images from GCR (optional)
gcloud container images delete gcr.io/evexia-wealth/tai-evexia-backend:latest --quiet
gcloud container images delete gcr.io/evexia-wealth/tai-evexia-frontend:latest --quiet
```

### Verify Cleanup

```bash
# Check no Cloud Run services
gcloud run services list --region us-central1

# Check no Cloud SQL instances
gcloud sql instances list

# Should show: "Listed 0 items." for both
```

---

## Quick Reference

### URLs After Deployment

```bash
# Get all URLs
BACKEND_URL=$(gcloud run services describe tai-evexia-backend --region us-central1 --format 'value(status.url)')
FRONTEND_URL=$(gcloud run services describe tai-evexia-frontend --region us-central1 --format 'value(status.url)')

echo "Frontend: $FRONTEND_URL"
echo "Backend:  $BACKEND_URL"
echo "API Docs: $BACKEND_URL/docs"
echo ""
echo "Login: admin@evexia.com / admin123"
```

### Check Status

```bash
# Cloud Run services
gcloud run services list --region us-central1

# Cloud SQL
gcloud sql instances list

# Recent logs
gcloud run services logs read tai-evexia-backend --region us-central1 --limit 20
```

### Cost Monitoring

```bash
# Current month costs
gcloud billing accounts list
# Then check Cloud Console > Billing
```

---

## Notes and Learnings

### Deployment 1 (YYYY-MM-DD HH:MM)
- Initial deployment
- Issues encountered:
- Solutions applied:
- Time taken:

### Deployment 2 (YYYY-MM-DD HH:MM)
- Changes made:
- Issues encountered:
- Solutions applied:
- Time taken:

---

**End of Runbook**

Keep this updated with each deployment to build institutional knowledge!
