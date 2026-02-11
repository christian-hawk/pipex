#!/bin/bash

# GCP Cloud Run Deployment Script for tai-evexia
# This script builds Docker images, pushes to GCR, and deploys to Cloud Run

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ID="${GCP_PROJECT_ID:-}"
REGION="${GCP_REGION:-us-central1}"

# Service names
BACKEND_SERVICE="tai-evexia-backend"
FRONTEND_SERVICE="tai-evexia-frontend"

# Image URLs
BACKEND_IMAGE="gcr.io/${PROJECT_ID}/${BACKEND_SERVICE}:latest"
FRONTEND_IMAGE="gcr.io/${PROJECT_ID}/${FRONTEND_SERVICE}:latest"

# ============================================================================
# Helper Functions
# ============================================================================

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_prerequisites() {
    log_info "Checking prerequisites..."

    if ! command -v gcloud &> /dev/null; then
        log_error "gcloud CLI not found. Install from: https://cloud.google.com/sdk/docs/install"
        exit 1
    fi

    if ! command -v docker &> /dev/null; then
        log_error "Docker not found. Please install Docker Desktop"
        exit 1
    fi

    if [ -z "$PROJECT_ID" ]; then
        log_error "GCP_PROJECT_ID environment variable not set"
        echo "Usage: export GCP_PROJECT_ID=your-project-id"
        echo "       ./deployment/deploy.sh"
        exit 1
    fi

    log_info "Setting GCP project: $PROJECT_ID"
    gcloud config set project "$PROJECT_ID"

    log_success "Prerequisites OK"
}

enable_apis() {
    log_info "Enabling GCP APIs..."
    gcloud services enable run.googleapis.com containerregistry.googleapis.com --quiet
    log_success "APIs enabled"
}

configure_docker() {
    log_info "Configuring Docker for GCR..."
    gcloud auth configure-docker --quiet
    log_success "Docker configured"
}

build_backend() {
    log_info "Building backend image..."
    cd "$(dirname "$0")/../backend"
    docker build --platform linux/amd64 -t "$BACKEND_IMAGE" .
    log_success "Backend built: $BACKEND_IMAGE"
}

build_frontend() {
    log_info "Building frontend image..."
    cd "$(dirname "$0")/../frontend"
    docker build --platform linux/amd64 -t "$FRONTEND_IMAGE" .
    log_success "Frontend built: $FRONTEND_IMAGE"
}

push_backend() {
    log_info "Pushing backend to GCR..."
    docker push "$BACKEND_IMAGE"
    log_success "Backend pushed"
}

push_frontend() {
    log_info "Pushing frontend to GCR..."
    docker push "$FRONTEND_IMAGE"
    log_success "Frontend pushed"
}

deploy_backend() {
    log_info "Deploying backend to Cloud Run..."

    # Note: For production, database credentials should be set via Secret Manager
    # This is a basic setup - update with your actual database connection string
    gcloud run deploy "$BACKEND_SERVICE" \
        --image "$BACKEND_IMAGE" \
        --platform managed \
        --region "$REGION" \
        --allow-unauthenticated \
        --memory 2Gi \
        --cpu 2 \
        --timeout 300 \
        --max-instances 10 \
        --min-instances 0 \
        --port 8080 \
        --set-env-vars "env=production,debug=false,cors_origins=*" \
        --set-env-vars "database_url=postgresql://evexia_user:apppwd@/evexia?host=/cloudsql/evexia-wealth:us-central1:tai-evexia-db" \
        --set-env-vars "database_username=evexia_user,database_password=apppwd" \
        --set-env-vars "apigw_api_key=changeme-in-production,jwt_secret_key=changeme-in-production" \
        --set-env-vars "REDTAIL_API_KEY=62888bde-f4db-49b4-92f4-f3c739e5f646,REDTAIL_USERNAME=TeammateAI,REDTAIL_PASSWORD=TeammateAI#2025,REDTAIL_USER_TOKEN=643F8365-A2B8-4952-B4A7-FDF916DCA624,REDTAIL_BASE_URL=https://crm.redtailtechnology.com/api/public/v1" \
        --set-env-vars "ORION_BASE_URL=https://api.orionadvisor.com/api/v1,ORION_API_KEY=eyJhbGciOiJodHRwOi8vd3d3LnczLm9yZy8yMDAxLzA0L3htbGRzaWctbW9yZSNobWFjLXNoYTUxMiIsInR5cCI6IkpXVCJ9.eyJBX0MiOiI0MDM2IiwiQV9VRCI6IjExOTQxODA5IiwiQV9FRCI6IjUiLCJVQ1AiOiJGYWxzZSIsIk1OIjoiT0MtQVBJLTIyMThEMjQ2IiwiQ0lEIjoiZjFmNTIyMWQtMGZjYi00MzBhLWJhNGMtMTllNGI5YjQ2NjJjIiwibmJmIjoxNzcwODA4MTc3LCJleHAiOjE3NzA4NDQxNzcsImlzcyI6Im9yaW9uIiwiYXVkIjoiaHR0cDovL3Nlc3Npb24ub3Jpb24ifQ.wlInrwCnFvMl-QFyzebea3ApapKbovO38qI2p8qJ7K1GpUNW8HLyqoCN6l_r4Yd0QoXY_8ZtAvUoKSrzezjtyg,ORION_SESSION_TOKEN=eyJhbGciOiJodHRwOi8vd3d3LnczLm9yZy8yMDAxLzA0L3htbGRzaWctbW9yZSNobWFjLXNoYTUxMiIsInR5cCI6IkpXVCJ9.eyJBX0MiOiI0MDM2IiwiQV9VRCI6IjExOTQxODA5IiwiQV9FRCI6IjUiLCJVQ1AiOiJGYWxzZSIsIk1OIjoiT0MtQVBJLTIyMThEMjQ2IiwiQ0lEIjoiZjFmNTIyMWQtMGZjYi00MzBhLWJhNGMtMTllNGI5YjQ2NjJjIiwibmJmIjoxNzcwODA4MTc3LCJleHAiOjE3NzA4NDQxNzcsImlzcyI6Im9yaW9uIiwiYXVkIjoiaHR0cDovL3Nlc3Npb24ub3Jpb24ifQ.wlInrwCnFvMl-QFyzebea3ApapKbovO38qI2p8qJ7K1GpUNW8HLyqoCN6l_r4Yd0QoXY_8ZtAvUoKSrzezjtyg" \
        --add-cloudsql-instances "evexia-wealth:us-central1:tai-evexia-db" \
        --quiet

    BACKEND_URL=$(gcloud run services describe "$BACKEND_SERVICE" --region "$REGION" --format 'value(status.url)')
    log_success "Backend deployed: $BACKEND_URL"
    echo "$BACKEND_URL" > /tmp/backend_url.txt
}

deploy_frontend() {
    log_info "Deploying frontend to Cloud Run..."
    
    BACKEND_URL=$(cat /tmp/backend_url.txt 2>/dev/null || echo "")
    API_URL_FLAG=""
    if [ -n "$BACKEND_URL" ]; then
        API_URL_FLAG="--set-env-vars=API_URL=${BACKEND_URL}/api/v1"
    fi

    gcloud run deploy "$FRONTEND_SERVICE" \
        --image "$FRONTEND_IMAGE" \
        --platform managed \
        --region "$REGION" \
        --allow-unauthenticated \
        --memory 512Mi \
        --cpu 1 \
        --timeout 60 \
        --max-instances 5 \
        --min-instances 0 \
        --port 8080 \
        $API_URL_FLAG \
        --quiet

    FRONTEND_URL=$(gcloud run services describe "$FRONTEND_SERVICE" --region "$REGION" --format 'value(status.url)')
    log_success "Frontend deployed: $FRONTEND_URL"
}

print_summary() {
    echo ""
    echo "=========================================="
    echo "  Deployment Complete!"
    echo "=========================================="
    echo ""
    
    BACKEND_URL=$(cat /tmp/backend_url.txt 2>/dev/null || gcloud run services describe "$BACKEND_SERVICE" --region "$REGION" --format 'value(status.url)' 2>/dev/null || echo "Not deployed")
    FRONTEND_URL=$(gcloud run services describe "$FRONTEND_SERVICE" --region "$REGION" --format 'value(status.url)' 2>/dev/null || echo "Not deployed")
    
    echo "Backend:  $BACKEND_URL"
    echo "Frontend: $FRONTEND_URL"
    echo "API Docs: ${BACKEND_URL}/docs"
    echo ""
    echo "Next steps:"
    echo "  1. Visit $FRONTEND_URL"
    echo "  2. Configure secrets (see deployment/CONFIGURATION.md)"
    echo ""
}

main() {
    echo "=================================================="
    echo "  tai-evexia GCP Cloud Run Deployment"
    echo "=================================================="
    echo ""
    echo "Project:  $PROJECT_ID"
    echo "Region:   $REGION"
    echo ""

    DEPLOY_BACKEND=true
    DEPLOY_FRONTEND=true

    while [[ $# -gt 0 ]]; do
        case $1 in
            --backend-only) DEPLOY_FRONTEND=false; shift ;;
            --frontend-only) DEPLOY_BACKEND=false; shift ;;
            --project) PROJECT_ID="$2"; shift 2 ;;
            --region) REGION="$2"; shift 2 ;;
            *)
                log_error "Unknown option: $1"
                echo "Usage: $0 [--backend-only] [--frontend-only] [--project ID] [--region REGION]"
                exit 1
                ;;
        esac
    done

    check_prerequisites
    enable_apis
    configure_docker

    if [ "$DEPLOY_BACKEND" = true ]; then
        build_backend
        push_backend
        deploy_backend
    fi

    if [ "$DEPLOY_FRONTEND" = true ]; then
        build_frontend
        push_frontend
        deploy_frontend
    fi

    print_summary
}

main "$@"
