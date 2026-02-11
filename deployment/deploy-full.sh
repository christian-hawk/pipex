#!/bin/bash

# Complete GCP Deployment Script for tai-evexia
# Includes Cloud SQL setup, Docker builds, GCR push, and Cloud Run deployment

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
DB_INSTANCE_NAME="${DB_INSTANCE_NAME:-tai-evexia-db}"
DB_NAME="${DB_NAME:-evexia}"
DB_USER="${DB_USER:-evexia_user}"

# Image URLs
BACKEND_IMAGE="gcr.io/${PROJECT_ID}/${BACKEND_SERVICE}:latest"
FRONTEND_IMAGE="gcr.io/${PROJECT_ID}/${FRONTEND_SERVICE}:latest"

# Flags
WITH_CLOUDSQL=false
CLOUDSQL_ONLY=false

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
        echo "       ./deployment/deploy-full.sh --with-cloudsql"
        exit 1
    fi

    log_info "Setting GCP project: $PROJECT_ID"
    gcloud config set project "$PROJECT_ID"

    log_success "Prerequisites OK"
}

enable_apis() {
    log_info "Enabling GCP APIs..."
    gcloud services enable \
        run.googleapis.com \
        containerregistry.googleapis.com \
        sqladmin.googleapis.com \
        servicenetworking.googleapis.com \
        --quiet
    log_success "APIs enabled"
}

# ============================================================================
# Cloud SQL Functions
# ============================================================================

create_cloudsql_instance() {
    log_info "Creating Cloud SQL instance: $DB_INSTANCE_NAME"

    # Check if instance already exists
    if gcloud sql instances describe "$DB_INSTANCE_NAME" &>/dev/null; then
        log_warning "Cloud SQL instance $DB_INSTANCE_NAME already exists"
        return 0
    fi

    # Generate secure password
    if [ -z "$DB_PASSWORD" ]; then
        DB_PASSWORD=$(openssl rand -base64 32 | tr -d "=+/" | cut -c1-25)
        echo "$DB_PASSWORD" > /tmp/db_password.txt
        log_info "Generated database password (saved to /tmp/db_password.txt)"
    fi

    log_info "Creating instance (this takes 5-10 minutes)..."
    gcloud sql instances create "$DB_INSTANCE_NAME" \
        --database-version=POSTGRES_16 \
        --edition=ENTERPRISE \
        --tier=db-g1-small \
        --region="$REGION" \
        --backup-start-time=03:00 \
        --backup \
        --retained-backups-count=7 \
        --root-password="$DB_PASSWORD" \
        --quiet

    log_success "Cloud SQL instance created"
}

configure_cloudsql_public_access() {
    log_info "Configuring public IP access..."

    gcloud sql instances patch "$DB_INSTANCE_NAME" \
        --assign-ip \
        --authorized-networks=0.0.0.0/0 \
        --quiet

    log_warning "Database is publicly accessible (0.0.0.0/0) - FOR DEMO ONLY"
    log_success "Public access configured"
}

create_database_and_user() {
    log_info "Creating database and user..."

    # Load password if not set
    if [ -z "$DB_PASSWORD" ]; then
        if [ -f /tmp/db_password.txt ]; then
            DB_PASSWORD=$(cat /tmp/db_password.txt)
        else
            log_error "Database password not found"
            exit 1
        fi
    fi

    # Create database
    if ! gcloud sql databases describe "$DB_NAME" --instance="$DB_INSTANCE_NAME" &>/dev/null; then
        gcloud sql databases create "$DB_NAME" \
            --instance="$DB_INSTANCE_NAME" \
            --quiet
        log_success "Database $DB_NAME created"
    else
        log_warning "Database $DB_NAME already exists"
    fi

    # Create user
    if ! gcloud sql users describe "$DB_USER" --instance="$DB_INSTANCE_NAME" &>/dev/null; then
        gcloud sql users create "$DB_USER" \
            --instance="$DB_INSTANCE_NAME" \
            --password="$DB_PASSWORD" \
            --quiet
        log_success "User $DB_USER created"
    else
        log_warning "User $DB_USER already exists"
    fi
}

get_cloudsql_details() {
    log_info "Retrieving Cloud SQL connection details..."

    # Get public IP
    DB_PUBLIC_IP=$(gcloud sql instances describe "$DB_INSTANCE_NAME" \
        --format='value(ipAddresses[0].ipAddress)')

    # Get connection name
    DB_CONNECTION_NAME=$(gcloud sql instances describe "$DB_INSTANCE_NAME" \
        --format='value(connectionName)')

    # Load password
    if [ -z "$DB_PASSWORD" ]; then
        if [ -f /tmp/db_password.txt ]; then
            DB_PASSWORD=$(cat /tmp/db_password.txt)
        else
            log_error "Database password not found. Please set DB_PASSWORD environment variable."
            exit 1
        fi
    fi

    # Build DATABASE_URL
    DATABASE_URL="postgresql://${DB_USER}:${DB_PASSWORD}@${DB_PUBLIC_IP}:5432/${DB_NAME}"

    echo ""
    log_success "Cloud SQL Details:"
    echo "  Public IP:       $DB_PUBLIC_IP"
    echo "  Connection Name: $DB_CONNECTION_NAME"
    echo "  Database:        $DB_NAME"
    echo "  User:            $DB_USER"
    echo "  Password:        $DB_PASSWORD"
    echo "  DATABASE_URL:    $DATABASE_URL"
    echo ""

    # Save to file
    cat > /tmp/cloudsql_details.txt <<EOF
Cloud SQL Connection Details
============================
Public IP:       $DB_PUBLIC_IP
Connection Name: $DB_CONNECTION_NAME
Database:        $DB_NAME
User:            $DB_USER
Password:        $DB_PASSWORD

DATABASE_URL:
$DATABASE_URL

Backend Environment Variables:
DATABASE_URL=$DATABASE_URL
EOF

    log_success "Connection details saved to /tmp/cloudsql_details.txt"
}

setup_cloudsql() {
    log_info "Starting Cloud SQL setup..."
    create_cloudsql_instance
    configure_cloudsql_public_access
    create_database_and_user
    get_cloudsql_details
    log_success "Cloud SQL setup complete"
}

# ============================================================================
# Docker Functions
# ============================================================================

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

# ============================================================================
# Cloud Run Deployment Functions
# ============================================================================

deploy_backend() {
    log_info "Deploying backend to Cloud Run..."

    # Build environment variables
    ENV_VARS="ENVIRONMENT=production,PORT=8080,ENV=production"

    # Add database URL if Cloud SQL is configured
    if [ "$WITH_CLOUDSQL" = true ]; then
        if [ -z "$DATABASE_URL" ]; then
            get_cloudsql_details
        fi
        ENV_VARS="${ENV_VARS},DATABASE_URL=${DATABASE_URL}"
    fi

    # Add JWT secret
    JWT_SECRET="${JWT_SECRET_KEY:-$(openssl rand -base64 32)}"
    ENV_VARS="${ENV_VARS},JWT_SECRET_KEY=${JWT_SECRET}"

    # Add admin password
    ADMIN_PASSWORD="${ADMIN_DEFAULT_PASSWORD:-admin123}"
    ENV_VARS="${ENV_VARS},ADMIN_DEFAULT_PASSWORD=${ADMIN_PASSWORD}"

    # Add CORS origins
    ENV_VARS="${ENV_VARS},CORS_ORIGINS=*"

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
        --set-env-vars "$ENV_VARS" \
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

# ============================================================================
# Summary Functions
# ============================================================================

print_summary() {
    echo ""
    echo "==========================================="
    echo "  Deployment Complete!"
    echo "==========================================="
    echo ""

    BACKEND_URL=$(cat /tmp/backend_url.txt 2>/dev/null || gcloud run services describe "$BACKEND_SERVICE" --region "$REGION" --format 'value(status.url)' 2>/dev/null || echo "Not deployed")
    FRONTEND_URL=$(gcloud run services describe "$FRONTEND_SERVICE" --region "$REGION" --format 'value(status.url)' 2>/dev/null || echo "Not deployed")

    echo "Backend:  $BACKEND_URL"
    echo "Frontend: $FRONTEND_URL"
    echo "API Docs: ${BACKEND_URL}/docs"
    echo ""

    if [ "$WITH_CLOUDSQL" = true ]; then
        echo "Cloud SQL:"
        echo "  Instance: $DB_INSTANCE_NAME"
        echo "  Database: $DB_NAME"
        echo "  Details:  /tmp/cloudsql_details.txt"
        echo ""
    fi

    echo "Default Login:"
    echo "  Email:    admin@evexia.com"
    echo "  Password: ${ADMIN_DEFAULT_PASSWORD:-admin123}"
    echo ""

    echo "Next steps:"
    echo "  1. Visit $FRONTEND_URL"
    echo "  2. Login with default credentials"
    if [ "$WITH_CLOUDSQL" = true ]; then
        echo "  3. DELETE Cloud SQL after demo: gcloud sql instances delete $DB_INSTANCE_NAME"
    fi
    echo ""
}

# ============================================================================
# Main Function
# ============================================================================

show_usage() {
    cat <<EOF
Usage: $0 [OPTIONS]

Options:
    --with-cloudsql          Create Cloud SQL instance and deploy with database
    --cloudsql-only          Only set up Cloud SQL (no deployment)
    --backend-only           Deploy only backend
    --frontend-only          Deploy only frontend
    --project PROJECT_ID     Set GCP project ID
    --region REGION          Set GCP region (default: us-central1)
    --db-instance NAME       Set Cloud SQL instance name (default: tai-evexia-db)
    --db-password PASSWORD   Set database password (auto-generated if not provided)
    -h, --help               Show this help message

Examples:
    # Full deployment with Cloud SQL
    export GCP_PROJECT_ID=my-project
    $0 --with-cloudsql

    # Only set up Cloud SQL
    $0 --cloudsql-only

    # Deploy without Cloud SQL
    $0

    # Deploy only backend
    $0 --backend-only --with-cloudsql

EOF
}

main() {
    echo "==================================================="
    echo "  tai-evexia GCP Cloud Run Deployment"
    echo "==================================================="
    echo ""
    echo "Project:  $PROJECT_ID"
    echo "Region:   $REGION"
    echo ""

    DEPLOY_BACKEND=true
    DEPLOY_FRONTEND=true

    # Parse arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            --with-cloudsql)
                WITH_CLOUDSQL=true
                shift
                ;;
            --cloudsql-only)
                CLOUDSQL_ONLY=true
                WITH_CLOUDSQL=true
                DEPLOY_BACKEND=false
                DEPLOY_FRONTEND=false
                shift
                ;;
            --backend-only)
                DEPLOY_FRONTEND=false
                shift
                ;;
            --frontend-only)
                DEPLOY_BACKEND=false
                shift
                ;;
            --project)
                PROJECT_ID="$2"
                shift 2
                ;;
            --region)
                REGION="$2"
                shift 2
                ;;
            --db-instance)
                DB_INSTANCE_NAME="$2"
                shift 2
                ;;
            --db-password)
                DB_PASSWORD="$2"
                shift 2
                ;;
            -h|--help)
                show_usage
                exit 0
                ;;
            *)
                log_error "Unknown option: $1"
                show_usage
                exit 1
                ;;
        esac
    done

    # Run deployment steps
    check_prerequisites
    enable_apis

    if [ "$WITH_CLOUDSQL" = true ]; then
        setup_cloudsql
    fi

    if [ "$CLOUDSQL_ONLY" = true ]; then
        print_summary
        exit 0
    fi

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
