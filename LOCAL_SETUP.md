# Local Development Setup

This document provides instructions for setting up and running the Evexia application locally using Docker Compose.

## Prerequisites

- Docker and Docker Compose installed on your machine
- Git for version control
- Sufficient disk space for Docker images and volumes

## Quick Start

1. **Start all services:**
   ```bash
   docker-compose up -d
   ```

2. **Access the applications:**
   - Frontend: http://localhost:4200
   - Backend API: http://localhost:8000
   - PgAdmin (optional): http://localhost:5050
     - Email: admin@evexia.local
     - Password: admin

## Services

The docker-compose configuration includes:

- **postgres**: PostgreSQL database (port 5432)
- **backend**: Python FastAPI backend (port 8000)
- **frontend**: Angular frontend (port 4200)
- **pgadmin**: Database management interface (port 5050, optional)

## Development Workflow

### Running Services

```bash
# Start all services
docker-compose up

# Start services in detached mode
docker-compose up -d

# Start specific services
docker-compose up backend frontend

# Include optional tools (like PgAdmin)
docker-compose --profile tools up -d
```

### Viewing Logs

```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs frontend

# Follow logs in real-time
docker-compose logs -f backend
```

### Stopping Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clean database)
docker-compose down -v
```

### Rebuilding Services

```bash
# Rebuild after code changes
docker-compose build

# Rebuild specific service
docker-compose build backend

# Rebuild and restart
docker-compose up --build
```

## Database Management

### Accessing PostgreSQL

```bash
# Connect to database via docker
docker-compose exec postgres psql -U user -d evexia

# Or use PgAdmin at http://localhost:5050
```

### Running Migrations

Migrations are automatically run when the backend starts. To run manually:

```bash
docker-compose exec backend python -m alembic upgrade head
```

## Troubleshooting

### Port Conflicts

If you get port binding errors, check if the ports are already in use:

```bash
# Check what's using port 4200 (frontend)
lsof -i :4200

# Check what's using port 8000 (backend)
lsof -i :8000

# Check what's using port 5432 (postgres)
lsof -i :5432
```

### Reset Everything

If you need a clean slate:

```bash
# Stop all services and remove volumes
docker-compose down -v

# Remove all images
docker-compose down --rmi all

# Start fresh
docker-compose up --build
```

### View Container Status

```bash
# See running containers
docker-compose ps

# See all containers (including stopped)
docker-compose ps -a
```

## Environment Variables

- Backend environment variables are configured in `backend/.env`
- Frontend environment is set in `app/src/environments/environment.dev.ts`
- Docker Compose environment variables are in `docker-compose.yml`

## Hot Reload

Both frontend and backend support hot reload in development:

- Frontend: Changes to Angular code will automatically trigger recompilation
- Backend: Changes to Python code will automatically restart the server

Note: If you modify package.json or requirements, you'll need to rebuild the containers.

## Current Branch Information

You are currently on the `local-test-merge` branch which includes:
- Backend API from `feat/1212831908084382-core-backend-api-v1`
- Frontend updates from `feat/client-page-update`

This is a local-only branch for testing and should not be pushed to remote.