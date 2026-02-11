# Docker Setup for Evexia Platform

## Architecture Overview

The Evexia platform consists of multiple services:
- **backend/** - Python FastAPI service (our data platform implementing ADR-001)
- **api/** - Nginx placeholder (will be deployed to ECS at dev-evexia-api.onteammateai.com)
- **app/** - Nginx placeholder (will be deployed to ECS at dev-evexia-app.onteammateai.com)
- **lambdas/** - Serverless functions for API Gateway

### AWS Infrastructure (Managed by DevOps)
- ECS for containerized services
- RDS PostgreSQL (replaces local postgres in production)
- API Gateway with Lambda functions
- S3, SQS, Secrets Manager
- Terraform for infrastructure as code

## Quick Start

1. **Initialize the project:**
   ```bash
   make init
   ```
   This will:
   - Create `.env` files from examples
   - Build Docker images
   - Start all services

2. **Access the services:**
   - PostgreSQL: `localhost:5432`
   - PgAdmin: `http://localhost:5050`
     - Email: `admin@evexia.local`
     - Password: `admin_password`

## Available Commands

```bash
make help          # Show all available commands
make up            # Start all services
make down          # Stop all services
make build         # Build/rebuild Docker images
make logs          # View logs from all services
make shell         # Open shell in backend container
make db-shell      # Open PostgreSQL shell
make migrate       # Run database migrations
make clean         # Remove containers and volumes (WARNING: Destroys data)
```

## Docker Services

### 1. PostgreSQL Database
- **Image:** postgres:16-alpine
- **Port:** 5432
- **Schemas:**
  - `external_data` - Read-only third-party data
  - `app` - Persistent user inputs
  - `compass` - Immutable snapshots
  - `public` - Auth and system tables

### 2. Backend Application
- **Python:** 3.13
- **Framework:** SQLAlchemy + Alembic
- **Dependencies:** Managed with Poetry
- **Multi-stage build:** Development and Production

### 3. PgAdmin (Development)
- **Port:** 5050
- **Purpose:** Database management UI

## Development Workflow

1. **Make changes to models:**
   ```bash
   # Edit files in backend/src/db/models/
   ```

2. **Create a new migration:**
   ```bash
   docker-compose exec backend python -m alembic revision --autogenerate -m "description"
   ```

3. **Apply migrations:**
   ```bash
   make migrate
   ```

4. **Access backend shell:**
   ```bash
   make shell
   # Then run Python commands
   python
   >>> from src.db.models import *
   ```

## Environment Variables

Key environment variables (see `.env.example`):
- `DATABASE_URL` - PostgreSQL connection string
- `POSTGRES_USER` - Database username
- `POSTGRES_PASSWORD` - Database password
- `POSTGRES_DB` - Database name

## Production Deployment

For production:
1. Use strong passwords in `.env`
2. Remove or secure PgAdmin service
3. Use production stage in Dockerfile:
   ```yaml
   backend:
     build:
       target: production
   ```
4. Add SSL/TLS for database connections
5. Implement proper backup strategy

## Troubleshooting

### Container won't start
```bash
make logs  # Check for errors
make clean # Clean everything and restart
make init
```

### Database connection issues
```bash
make db-logs  # Check database logs
docker-compose exec postgres pg_isready  # Check if DB is ready
```

### Migration issues
```bash
make migrate-history  # Check migration status
make migrate-down    # Rollback if needed
```