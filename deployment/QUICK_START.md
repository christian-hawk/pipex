# Quick Start - Deploy to GCP Cloud Run

**Time to deploy**: 10-15 minutes

---

## Prerequisites

1. **Google Cloud Account** with billing enabled
2. **gcloud CLI** installed: https://cloud.google.com/sdk/docs/install
3. **Docker** installed and running
4. **GCP Project** created

---

## Step 1: Set Environment Variables

```bash
# Set your GCP project ID
export GCP_PROJECT_ID="your-project-id-here"

# Optional: Set region (default: us-central1)
export GCP_REGION="us-central1"
```

---

## Step 2: Deploy Everything

```bash
# Run the deployment script
./deployment/deploy.sh
```

That's it! The script will:
1. ✅ Enable required GCP APIs
2. ✅ Configure Docker for GCR
3. ✅ Build backend Docker image
4. ✅ Build frontend Docker image
5. ✅ Push both images to Google Container Registry
6. ✅ Deploy backend to Cloud Run
7. ✅ Deploy frontend to Cloud Run
8. ✅ Output service URLs

---

## Step 3: Access Your Application

After deployment completes, you'll see:

```
Backend:  https://tai-evexia-backend-xxxxx.run.app
Frontend: https://tai-evexia-frontend-xxxxx.run.app
API Docs: https://tai-evexia-backend-xxxxx.run.app/docs
```

Visit the **Frontend URL** to access the application!

---

## Optional: Deploy Only Backend or Frontend

```bash
# Deploy only backend
./deployment/deploy.sh --backend-only

# Deploy only frontend
./deployment/deploy.sh --frontend-only

# Specify project and region
./deployment/deploy.sh --project my-project --region us-west1
```

---

## Configure Secrets (Required for Full Functionality)

The application needs API credentials for Redtail and Orion. Set them as environment variables in Cloud Run:

```bash
# Update backend service with credentials
gcloud run services update tai-evexia-backend \
    --region us-central1 \
    --set-env-vars "REDTAIL_API_KEY=your-key,REDTAIL_USERNAME=your-user,REDTAIL_PASSWORD=your-pass,ORION_CLIENT_ID=your-id,ORION_CLIENT_SECRET=your-secret,JWT_SECRET_KEY=your-jwt-secret"
```

---

## Estimated Costs

**Demo deployment** (~100 requests/day):
- Backend: $5-10/month
- Frontend: $2-5/month
- **Total**: ~$10-15/month

**Can delete when not in use**:
```bash
# Delete services to stop costs
gcloud run services delete tai-evexia-backend --region us-central1 --quiet
gcloud run services delete tai-evexia-frontend --region us-central1 --quiet
```

---

## Troubleshooting

### Build fails
- Ensure Docker is running
- Check you have enough disk space
- Try: `docker system prune -a`

### Deployment fails
- Verify `GCP_PROJECT_ID` is set correctly
- Check you're authenticated: `gcloud auth list`
- Ensure billing is enabled on your project

### Application errors
- Check logs: `gcloud run services logs read tai-evexia-backend --region us-central1`
- Verify environment variables are set

---

## Next Steps

1. **Set up database**: See `deployment/DATABASE_SETUP.md`
2. **Configure secrets**: See `deployment/SECRETS_SETUP.md`
3. **Add custom domain**: See `deployment/CUSTOM_DOMAIN.md`
4. **Monitor services**: See `deployment/MONITORING.md`

---

**Questions?** Check the full deployment guide in `deployment/README.md`
