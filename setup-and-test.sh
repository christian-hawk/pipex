#!/bin/bash
# Setup and test script for tai-evexia with Redtail/Orion integration
# This script:
# 1. Starts Docker services
# 2. Runs database migrations
# 3. Tests Redtail data extraction
# 4. Rebuilds frontend

set -e  # Exit on error

echo "================================================"
echo "Tai-Evexia Setup and Test Script"
echo "================================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Change to project directory
cd "$(dirname "$0")"
PROJECT_DIR=$(pwd)

echo -e "${YELLOW}Step 1: Starting Docker services...${NC}"
docker-compose up -d postgres
echo "Waiting for PostgreSQL to be ready..."
sleep 10

# Wait for postgres to be healthy
until docker-compose exec -T postgres pg_isready -U user -d evexia > /dev/null 2>&1; do
  echo "Waiting for PostgreSQL to be healthy..."
  sleep 2
done
echo -e "${GREEN}✓ PostgreSQL is ready${NC}"
echo ""

echo -e "${YELLOW}Step 2: Running database migrations...${NC}"
docker-compose up -d backend
sleep 5

# Run migrations
docker-compose exec -T backend alembic upgrade head
if [ $? -eq 0 ]; then
  echo -e "${GREEN}✓ Database migrations completed${NC}"
else
  echo -e "${RED}✗ Migration failed${NC}"
  exit 1
fi
echo ""

echo -e "${YELLOW}Step 3: Verifying backend API...${NC}"
# Wait for backend to be ready
max_attempts=30
attempt=0
until curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; do
  attempt=$((attempt + 1))
  if [ $attempt -gt $max_attempts ]; then
    echo -e "${RED}✗ Backend failed to start${NC}"
    docker-compose logs backend | tail -50
    exit 1
  fi
  echo "Waiting for backend to be ready... (attempt $attempt/$max_attempts)"
  sleep 2
done
echo -e "${GREEN}✓ Backend API is running${NC}"
echo ""

echo -e "${YELLOW}Step 4: Testing Redtail extraction...${NC}"
# Create test output directory
mkdir -p test_results

# Test Redtail extraction
if docker-compose exec -T backend python test_redtail_extraction.py > test_results/redtail_test.log 2>&1; then
  echo -e "${GREEN}✓ Redtail extraction test passed${NC}"
  echo "View detailed results: test_results/redtail_test.log"
else
  echo -e "${YELLOW}⚠ Redtail extraction test had issues (check test_results/redtail_test.log)${NC}"
fi
echo ""

echo -e "${YELLOW}Step 5: Testing CRM endpoints...${NC}"
# Test the CRM activity endpoint
if curl -s http://localhost:8000/api/v1/crm/activities/108722 | grep -q "exists"; then
  echo -e "${GREEN}✓ CRM activities endpoint is working${NC}"
else
  echo -e "${RED}✗ CRM activities endpoint failed${NC}"
fi
echo ""

echo -e "${YELLOW}Step 6: Testing Compass creation...${NC}"
# Test creating a compass
COMPASS_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/compass \
  -H "Content-Type: application/json" \
  -d '{"activityId": "108722"}')

if echo "$COMPASS_RESPONSE" | grep -q "id"; then
  COMPASS_ID=$(echo "$COMPASS_RESPONSE" | grep -o '"id":"[^"]*"' | cut -d'"' -f4)
  echo -e "${GREEN}✓ Compass created successfully (ID: $COMPASS_ID)${NC}"

  # Test getting compass data
  echo "Testing compass data retrieval..."
  COMPASS_DATA=$(curl -s "http://localhost:8000/api/v1/compass/session/$COMPASS_ID")

  # Check if contactInfo is populated
  if echo "$COMPASS_DATA" | grep -q "contactInfo"; then
    echo -e "${GREEN}✓ Compass includes contactInfo${NC}"
  else
    echo -e "${YELLOW}⚠ contactInfo not found in compass data${NC}"
  fi

  # Save compass response for inspection
  echo "$COMPASS_DATA" | python3 -m json.tool > test_results/compass_response.json 2>/dev/null || echo "$COMPASS_DATA" > test_results/compass_response.json
  echo "Full compass data saved to: test_results/compass_response.json"
else
  echo -e "${RED}✗ Compass creation failed${NC}"
  echo "$COMPASS_RESPONSE"
fi
echo ""

echo -e "${YELLOW}Step 7: Checking frontend build...${NC}"
if [ -d "app/dist" ]; then
  echo -e "${GREEN}✓ Frontend build exists${NC}"
  echo "To rebuild frontend: cd app && npm run build"
else
  echo -e "${YELLOW}⚠ Frontend not built yet${NC}"
  echo "To build frontend:"
  echo "  cd app"
  echo "  npm install"
  echo "  npm run build"
fi
echo ""

echo "================================================"
echo -e "${GREEN}Setup and Test Complete!${NC}"
echo "================================================"
echo ""
echo "Services Status:"
docker-compose ps
echo ""
echo "Next Steps:"
echo "1. View test results in test_results/ directory"
echo "2. Access backend API: http://localhost:8000/docs"
echo "3. Access frontend: http://localhost:4200 (if ng serve is running)"
echo ""
echo "Useful Commands:"
echo "  docker-compose logs -f backend    # View backend logs"
echo "  docker-compose logs -f postgres   # View database logs"
echo "  docker-compose down              # Stop all services"
echo "  docker-compose up -d             # Start all services"
