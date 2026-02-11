# Cloud SQL Setup Guide

Complete guide for setting up Cloud SQL PostgreSQL for tai-evexia demo deployment.

## Overview

This setup creates a **public Cloud SQL instance** with password protection. This is suitable for demos and temporary deployments but **NOT recommended for production**.

For production, you should use:
- Private IP with VPC peering
- Cloud SQL Proxy
- IAM authentication
- Automated backups

## Quick Setup (Automated)

The deployment script handles Cloud SQL setup automatically:

```bash
export GCP_PROJECT_ID="your-project-id"
./deployment/deploy.sh --with-cloudsql
```

This will:
1. Create Cloud SQL PostgreSQL 16 instance
2. Set up database and user
3. Configure public IP with authorized networks
4. Deploy Cloud Run services with database connection
5. Run database migrations

## Manual Setup (Step-by-Step)

If you prefer manual setup or need to troubleshoot:

### 1. Create Cloud SQL Instance

```bash
# Set variables
export GCP_PROJECT_ID="your-project-id"
export GCP_REGION="us-central1"
export DB_INSTANCE_NAME="tai-evexia-db"
export DB_NAME="evexia"
export DB_USER="evexia_user"
export DB_PASSWORD="$(openssl rand -base64 32)"  # Generate secure password

# Create Cloud SQL instance (takes 5-10 minutes)
gcloud sql instances create $DB_INSTANCE_NAME \
    --project=$GCP_PROJECT_ID \
    --database-version=POSTGRES_16 \
    --tier=db-f1-micro \
    --region=$GCP_REGION \
    --network-tier=PREMIUM \
    --backup-start-time=03:00 \
    --enable-bin-log \
    --backup \
    --enable-point-in-time-recovery \
    --retained-backups-count=7 \
    --retained-transaction-log-days=7 \
    --root-password="${DB_PASSWORD}"
```

### 2. Configure Public Access

**⚠️ WARNING**: This makes the database publicly accessible. Only use for demos.

```bash
# Allow public IP access
gcloud sql instances patch $DB_INSTANCE_NAME \
    --assign-ip \
    --authorized-networks=0.0.0.0/0

# Get the public IP
gcloud sql instances describe $DB_INSTANCE_NAME \
    --format='value(ipAddresses[0].ipAddress)'
```

### 3. Create Database and User

```bash
# Create database
gcloud sql databases create $DB_NAME \
    --instance=$DB_INSTANCE_NAME

# Create user
gcloud sql users create $DB_USER \
    --instance=$DB_INSTANCE_NAME \
    --password=$DB_PASSWORD

# Store password securely
echo "Database Password: $DB_PASSWORD"
echo "IMPORTANT: Save this password - you'll need it for Cloud Run deployment"
```

### 4. Get Connection Details

```bash
# Get connection name (format: project:region:instance)
CONNECTION_NAME=$(gcloud sql instances describe $DB_INSTANCE_NAME \
    --format='value(connectionName)')

echo "Connection Name: $CONNECTION_NAME"

# Get public IP
PUBLIC_IP=$(gcloud sql instances describe $DB_INSTANCE_NAME \
    --format='value(ipAddresses[0].ipAddress)')

echo "Public IP: $PUBLIC_IP"

# Build DATABASE_URL
DATABASE_URL="postgresql://${DB_USER}:${DB_PASSWORD}@${PUBLIC_IP}:5432/${DB_NAME}"
echo "DATABASE_URL: $DATABASE_URL"
```

### 5. Test Connection Locally

```bash
# Install PostgreSQL client (if not already installed)
# macOS: brew install postgresql
# Ubuntu: sudo apt-get install postgresql-client

# Test connection
psql "$DATABASE_URL" -c "SELECT version();"
```

## Database Configuration

### Instance Specifications

**db-f1-micro** (Demo/Development):
- Shared CPU (0.6 vCPU)
- 0.6 GB RAM
- **Cost**: ~$7-15/month
- **Best for**: Demos, testing, small apps

**db-g1-small** (Small Production):
- Shared CPU (1.7 vCPU)
- 1.7 GB RAM
- **Cost**: ~$25-35/month
- **Best for**: Small production apps

**db-n1-standard-1** (Production):
- Dedicated CPU (1 vCPU)
- 3.75 GB RAM
- **Cost**: ~$50-70/month
- **Best for**: Production workloads

### Connection Options

#### Option 1: Public IP (Current Setup)
✅ **Pros**: Simple, no VPC configuration
❌ **Cons**: Less secure, exposed to internet
💰 **Cost**: No additional cost

**Use for**: Demos, temporary deployments

#### Option 2: Private IP with VPC
✅ **Pros**: Secure, not exposed to internet
❌ **Cons**: Requires VPC configuration
💰 **Cost**: VPC peering charges may apply

**Use for**: Production deployments

#### Option 3: Cloud SQL Proxy
✅ **Pros**: Secure, encrypted connection
❌ **Cons**: Requires proxy sidecar in Cloud Run
💰 **Cost**: No additional cost

**Use for**: Enhanced security without VPC

## Cloud Run Integration

### Environment Variables

When deploying Cloud Run, set these environment variables:

```bash
DATABASE_URL=postgresql://USER:PASSWORD@PUBLIC_IP:5432/evexia
```

Or use individual variables:

```bash
DB_HOST=PUBLIC_IP
DB_PORT=5432
DB_NAME=evexia
DB_USER=evexia_user
DB_PASSWORD=your-secure-password
```

### Cloud SQL Connection String

For Cloud SQL Proxy (more secure):

```bash
# Add Cloud SQL connection to Cloud Run
gcloud run deploy tai-evexia-backend \
    --add-cloudsql-instances=$CONNECTION_NAME \
    --set-env-vars="DATABASE_URL=postgresql://USER:PASSWORD@/evexia?host=/cloudsql/$CONNECTION_NAME"
```

## Database Migrations

The backend automatically runs migrations on startup via the `lifespan` function in `src/main.py`:

```python
# Automatic on startup:
1. Creates schemas (external_data, compass, app, auth)
2. Creates all tables via SQLAlchemy
3. Seeds default admin user
```

For manual migrations:

```bash
# Connect to backend container
docker exec -it tai-evexia-gcp-backend bash

# Run Alembic migrations
cd /app
alembic upgrade head
```

## Security Best Practices

### For Demo (Current Setup)
- ✅ Strong password (32+ characters)
- ✅ Authorized networks only (or 0.0.0.0/0 for quick demo)
- ✅ SSL required
- ✅ Delete instance after demo

### For Production
- 🔒 Use Private IP with VPC
- 🔒 Use Cloud SQL Proxy
- 🔒 Enable IAM authentication
- 🔒 Restrict authorized networks
- 🔒 Enable automatic backups
- 🔒 Enable point-in-time recovery
- 🔒 Use Secret Manager for credentials
- 🔒 Enable audit logging
- 🔒 Regular security reviews

## Monitoring

### Check Instance Status

```bash
# Instance details
gcloud sql instances describe $DB_INSTANCE_NAME

# List databases
gcloud sql databases list --instance=$DB_INSTANCE_NAME

# List users
gcloud sql users list --instance=$DB_INSTANCE_NAME
```

### View Logs

```bash
# Recent database logs
gcloud sql operations list --instance=$DB_INSTANCE_NAME

# Cloud Run logs (database queries)
gcloud run services logs read tai-evexia-backend --region=$GCP_REGION
```

### Check Connections

```bash
# Active connections
gcloud sql operations list --instance=$DB_INSTANCE_NAME --limit=10
```

## Cleanup

### Delete Everything (After Demo)

```bash
# Delete Cloud SQL instance (WARNING: Deletes all data)
gcloud sql instances delete $DB_INSTANCE_NAME --quiet

# Verify deletion
gcloud sql instances list
```

### Costs After Deletion
Once deleted, you stop incurring charges immediately.

## Troubleshooting

### Cannot Connect to Database

1. **Check public IP is enabled**:
   ```bash
   gcloud sql instances describe $DB_INSTANCE_NAME \
       --format='value(ipAddresses[0].ipAddress)'
   ```

2. **Check authorized networks**:
   ```bash
   gcloud sql instances describe $DB_INSTANCE_NAME \
       --format='value(settings.ipConfiguration.authorizedNetworks)'
   ```

3. **Test connection locally**:
   ```bash
   psql "postgresql://USER:PASSWORD@PUBLIC_IP:5432/evexia" -c "SELECT 1;"
   ```

### Cloud Run Cannot Connect

1. **Check environment variables**:
   ```bash
   gcloud run services describe tai-evexia-backend \
       --region=$GCP_REGION \
       --format='value(spec.template.spec.containers[0].env)'
   ```

2. **Check Cloud Run logs**:
   ```bash
   gcloud run services logs read tai-evexia-backend \
       --region=$GCP_REGION \
       --limit=50
   ```

3. **Verify DATABASE_URL format**:
   - Should be: `postgresql://user:password@host:5432/database`
   - Check for special characters in password (may need URL encoding)

### Instance Won't Start

```bash
# Check instance state
gcloud sql instances describe $DB_INSTANCE_NAME \
    --format='value(state)'

# If RUNNABLE, it's ready
# If PENDING_CREATE, wait a few minutes
# If FAILED, check operations list for errors

# Check recent operations
gcloud sql operations list --instance=$DB_INSTANCE_NAME --limit=5
```

## Cost Estimation

### Demo Deployment (1 day)
- db-f1-micro: ~$0.50/day
- Storage (10GB): ~$0.05/day
- **Total**: ~$0.55/day

### Monthly Costs (If Kept Running)
- db-f1-micro: ~$7-15/month
- db-g1-small: ~$25-35/month
- Storage (10GB): ~$1.70/month
- Backups (7 days): ~$0.80/month

### Cost Optimization
- Delete after demo: $0.55 total
- Stop instance when not in use (Cloud Run scales to zero automatically)
- Use smallest tier for demos

## Next Steps

After Cloud SQL is set up:

1. ✅ Update backend deployment with DATABASE_URL
2. ✅ Deploy backend to Cloud Run
3. ✅ Verify database migrations run successfully
4. ✅ Test application connectivity
5. ✅ Delete instance after demo

---

**Questions?** Check the main deployment guide in `deployment/README.md`
