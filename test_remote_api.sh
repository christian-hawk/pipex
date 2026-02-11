#!/bin/bash

# Test Remote API Endpoints for tai-evexia
# This script tests all key API endpoints against the deployed Cloud Run backend

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
API_BASE_URL="https://tai-evexia-backend-tn4azkj5fa-uc.a.run.app/api/v1"
TEST_EMAIL="admin@evexia.com"
TEST_PASSWORD="admin123"

# Test results tracking
TESTS_PASSED=0
TESTS_FAILED=0

# Helper functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[✓ PASS]${NC} $1"
    ((TESTS_PASSED++))
}

log_error() {
    echo -e "${RED}[✗ FAIL]${NC} $1"
    ((TESTS_FAILED++))
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

test_endpoint() {
    local name=$1
    local method=$2
    local endpoint=$3
    local expected_status=$4
    local headers=$5
    local data=$6

    echo ""
    log_info "Testing: $name"
    echo "  URL: $method $API_BASE_URL$endpoint"

    if [ -n "$data" ]; then
        response=$(curl -s -w "\n%{http_code}" -X "$method" \
            "$API_BASE_URL$endpoint" \
            -H "Content-Type: application/json" \
            $headers \
            -d "$data")
    else
        response=$(curl -s -w "\n%{http_code}" -X "$method" \
            "$API_BASE_URL$endpoint" \
            $headers)
    fi

    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | sed '$d')

    if [ "$http_code" -eq "$expected_status" ]; then
        log_success "$name (Status: $http_code)"
        if [ -n "$body" ] && [ "$body" != "null" ]; then
            echo "  Response preview: $(echo "$body" | jq -r '.' 2>/dev/null | head -n 3 || echo "$body" | head -c 100)"
        fi
        echo "$body"
        return 0
    else
        log_error "$name (Expected: $expected_status, Got: $http_code)"
        echo "  Response: $body"
        echo ""
        return 1
    fi
}

# Start testing
echo "=========================================="
echo "  Remote API Testing"
echo "=========================================="
echo ""
echo "API Base URL: $API_BASE_URL"
echo "Test User: $TEST_EMAIL"
echo ""

# Test 1: Health check / root endpoint
test_endpoint \
    "Root Endpoint" \
    "GET" \
    "/" \
    200 \
    "" \
    "" > /tmp/root_response.txt || true

# Test 2: Login
log_info "Authenticating..."

# Do login request directly to capture clean JSON response
login_json=$(curl -s -X POST \
    "$API_BASE_URL/auth/login" \
    -H "Content-Type: application/json" \
    -d "{\"email\":\"$TEST_EMAIL\",\"password\":\"$TEST_PASSWORD\"}")

http_code=$(curl -s -w "%{http_code}" -o /dev/null -X POST \
    "$API_BASE_URL/auth/login" \
    -H "Content-Type: application/json" \
    -d "{\"email\":\"$TEST_EMAIL\",\"password\":\"$TEST_PASSWORD\"}")

if [ "$http_code" -eq 200 ]; then
    log_success "Login (Status: $http_code)"
    echo "  Response preview: $(echo "$login_json" | jq -r '.' | head -n 3)"
else
    log_error "Login failed (Status: $http_code)"
    echo "  Response: $login_json"
    exit 1
fi

# Extract access token (handle both camelCase and snake_case)
ACCESS_TOKEN=$(echo "$login_json" | jq -r '.accessToken // .access_token // empty' 2>/dev/null || echo "")
if [ -z "$ACCESS_TOKEN" ] || [ "$ACCESS_TOKEN" = "null" ]; then
    log_error "Failed to extract access token from login response"
    echo "Login response: $login_json"
    exit 1
fi

log_success "Authentication successful, token obtained"
AUTH_HEADER="-H 'Authorization: Bearer $ACCESS_TOKEN'"

# Test 3: Get current user
eval test_endpoint \
    "Get Current User" \
    "GET" \
    "/auth/me" \
    200 \
    "$AUTH_HEADER" \
    "" > /tmp/user_response.txt || true

# Test 4: List households
households_response=$(eval test_endpoint \
    "List Households" \
    "GET" \
    "/households?page=1&limit=10" \
    200 \
    "$AUTH_HEADER" \
    "") || {
    log_error "Failed to get households"
}

# Extract first household ID for subsequent tests
HOUSEHOLD_ID=$(echo "$households_response" | jq -r '.items[0].id // empty' 2>/dev/null || echo "")
if [ -n "$HOUSEHOLD_ID" ] && [ "$HOUSEHOLD_ID" != "null" ]; then
    log_info "Found household ID: $HOUSEHOLD_ID"
else
    log_warning "No households found in response"
fi

# Test 5: Get specific household (if we have an ID)
if [ -n "$HOUSEHOLD_ID" ] && [ "$HOUSEHOLD_ID" != "null" ]; then
    eval test_endpoint \
        "Get Household by ID" \
        "GET" \
        "/households/$HOUSEHOLD_ID" \
        200 \
        "$AUTH_HEADER" \
        "" > /tmp/household_response.txt || true
fi

# Test 6: List activities
activities_response=$(eval test_endpoint \
    "List Activities" \
    "GET" \
    "/activities?page=1&limit=10" \
    200 \
    "$AUTH_HEADER" \
    "") || {
    log_error "Failed to get activities"
}

# Test 7: List compass snapshots
snapshots_response=$(eval test_endpoint \
    "List Compass Snapshots" \
    "GET" \
    "/compass/snapshots?page=1&limit=10" \
    200 \
    "$AUTH_HEADER" \
    "") || {
    log_error "Failed to get snapshots"
}

# Extract first snapshot ID for subsequent tests
SNAPSHOT_ID=$(echo "$snapshots_response" | jq -r '.items[0].report_id // empty' 2>/dev/null || echo "")
if [ -n "$SNAPSHOT_ID" ] && [ "$SNAPSHOT_ID" != "null" ]; then
    log_info "Found snapshot ID: $SNAPSHOT_ID"
else
    log_warning "No snapshots found in response"
fi

# Test 8: Get specific snapshot (if we have an ID)
if [ -n "$SNAPSHOT_ID" ] && [ "$SNAPSHOT_ID" != "null" ]; then
    eval test_endpoint \
        "Get Snapshot by ID" \
        "GET" \
        "/compass/snapshots/$SNAPSHOT_ID" \
        200 \
        "$AUTH_HEADER" \
        "" > /tmp/snapshot_response.txt || true
fi

# Test 9: List meetings
eval test_endpoint \
    "List Meetings" \
    "GET" \
    "/meetings?page=1&limit=10" \
    200 \
    "$AUTH_HEADER" \
    "" > /tmp/meetings_response.txt || true

# Test 10: List calculations (if household exists)
if [ -n "$HOUSEHOLD_ID" ] && [ "$HOUSEHOLD_ID" != "null" ]; then
    eval test_endpoint \
        "Get Household Calculations" \
        "GET" \
        "/calculations/$HOUSEHOLD_ID" \
        200 \
        "$AUTH_HEADER" \
        "" > /tmp/calculations_response.txt || true
fi

# Test 11: API docs endpoint
test_endpoint \
    "API Documentation (OpenAPI)" \
    "GET" \
    "/openapi.json" \
    200 \
    "" \
    "" > /tmp/openapi_response.txt || true

# Test 12: Test CORS headers with OPTIONS request
echo ""
log_info "Testing CORS headers..."
cors_response=$(curl -s -i -X OPTIONS \
    "$API_BASE_URL/households" \
    -H "Origin: https://tai-evexia-frontend-tn4azkj5fa-uc.a.run.app" \
    -H "Access-Control-Request-Method: GET" \
    -H "Access-Control-Request-Headers: Authorization")

if echo "$cors_response" | grep -q "Access-Control-Allow-Origin"; then
    log_success "CORS headers present"
    echo "$cors_response" | grep "Access-Control-Allow"
else
    log_error "CORS headers missing or incorrect"
    echo "$cors_response"
fi

# Print summary
echo ""
echo "=========================================="
echo "  Test Summary"
echo "=========================================="
echo ""
echo -e "${GREEN}Tests Passed: $TESTS_PASSED${NC}"
echo -e "${RED}Tests Failed: $TESTS_FAILED${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed!${NC}"
    exit 0
else
    echo -e "${RED}✗ Some tests failed${NC}"
    exit 1
fi
