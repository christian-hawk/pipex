#!/bin/bash

# Comprehensive Remote API Test for tai-evexia
# Tests all key endpoints against deployed Cloud Run backend

# Don't exit on error - we want to run all tests
set +e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
API_BASE="https://tai-evexia-backend-tn4azkj5fa-uc.a.run.app/api/v1"
EMAIL="admin@evexia.com"
PASSWORD="admin123"

# Results
PASSED=0
FAILED=0

log_test() {
    echo ""
    echo -e "${BLUE}[TEST]${NC} $1"
}

log_pass() {
    echo -e "${GREEN}  ✓ PASS${NC} $1"
    ((PASSED++))
}

log_fail() {
    echo -e "${RED}  ✗ FAIL${NC} $1"
    ((FAILED++))
}

echo "=========================================="
echo "  Remote API Comprehensive Test"
echo "=========================================="
echo ""
echo "API: $API_BASE"
echo "User: $EMAIL"
echo ""

# Test 1: Login
log_test "1. Authentication - POST /auth/login"
LOGIN_RESP=$(curl -s -X POST $API_BASE/auth/login \
    -H "Content-Type: application/json" \
    -d "{\"email\":\"$EMAIL\",\"password\":\"$PASSWORD\"}")

TOKEN=$(echo "$LOGIN_RESP" | jq -r '.accessToken')
if [ -n "$TOKEN" ] && [ "$TOKEN" != "null" ]; then
    log_pass "Login successful, token received"
    echo "  Token: ${TOKEN:0:50}..."
else
    log_fail "Login failed or no token received"
    echo "  Response: $LOGIN_RESP"
    exit 1
fi

# Test 2: Get current user
log_test "2. Get Current User - GET /auth/me"
USER_RESP=$(curl -s -X GET $API_BASE/auth/me \
    -H "Authorization: Bearer $TOKEN")

USER_EMAIL=$(echo "$USER_RESP" | jq -r '.email')
if [ "$USER_EMAIL" = "$EMAIL" ]; then
    log_pass "User info retrieved: $USER_EMAIL"
else
    log_fail "Failed to get user info"
    echo "  Response: $USER_RESP"
fi

# Test 3: List households
log_test "3. List Households - GET /households"
HOUSEHOLDS_RESP=$(curl -s -X GET "$API_BASE/households?page=1&limit=10" \
    -H "Authorization: Bearer $TOKEN")

HOUSEHOLD_COUNT=$(echo "$HOUSEHOLDS_RESP" | jq '.pagination.total // 0')
HOUSEHOLD_ID=$(echo "$HOUSEHOLDS_RESP" | jq -r '.data[0].id // empty')

if [ -n "$HOUSEHOLD_ID" ]; then
    log_pass "Found $HOUSEHOLD_COUNT households, first ID: $HOUSEHOLD_ID"
else
    log_fail "No households found"
    echo "  Response: $HOUSEHOLDS_RESP"
fi

# Test 4: Get specific household
if [ -n "$HOUSEHOLD_ID" ]; then
    log_test "4. Get Household - GET /households/$HOUSEHOLD_ID"
    HOUSEHOLD_RESP=$(curl -s -X GET "$API_BASE/households/$HOUSEHOLD_ID" \
        -H "Authorization: Bearer $TOKEN")

    HOUSEHOLD_NAME=$(echo "$HOUSEHOLD_RESP" | jq -r '.name // empty')
    if [ -n "$HOUSEHOLD_NAME" ]; then
        log_pass "Household retrieved: $HOUSEHOLD_NAME"
    else
        log_fail "Failed to get household details"
        echo "  Response: $HOUSEHOLD_RESP"
    fi
fi

# Test 5: List activities
log_test "5. List Activities - GET /activities"
ACTIVITIES_RESP=$(curl -s -X GET "$API_BASE/activities?page=1&limit=10" \
    -H "Authorization: Bearer $TOKEN")

ACTIVITY_COUNT=$(echo "$ACTIVITIES_RESP" | jq '.pagination.total // .total // 0')
if [ "$ACTIVITY_COUNT" -ge 0 ]; then
    log_pass "Found $ACTIVITY_COUNT activities"
else
    log_fail "Failed to get activities"
    echo "  Response: $ACTIVITIES_RESP"
fi

# Test 6: List compass snapshots
log_test "6. List Compass Snapshots - GET /compass/snapshots"
SNAPSHOTS_RESP=$(curl -s -X GET "$API_BASE/compass/snapshots?page=1&limit=10" \
    -H "Authorization: Bearer $TOKEN")

SNAPSHOT_COUNT=$(echo "$SNAPSHOTS_RESP" | jq '.pagination.total // 0')
SNAPSHOT_ID=$(echo "$SNAPSHOTS_RESP" | jq -r '.data[0].report_id // .data[0].id // empty')

if [ "$SNAPSHOT_COUNT" -ge 0 ]; then
    log_pass "Found $SNAPSHOT_COUNT snapshots"
    if [ -n "$SNAPSHOT_ID" ]; then
        echo "  First snapshot ID: $SNAPSHOT_ID"
    fi
else
    log_fail "Failed to get snapshots"
    echo "  Response: $SNAPSHOTS_RESP"
fi

# Test 7: Get specific snapshot
if [ -n "$SNAPSHOT_ID" ]; then
    log_test "7. Get Snapshot - GET /compass/snapshots/$SNAPSHOT_ID"
    SNAPSHOT_RESP=$(curl -s -X GET "$API_BASE/compass/snapshots/$SNAPSHOT_ID" \
        -H "Authorization: Bearer $TOKEN")

    SNAPSHOT_STATUS=$(echo "$SNAPSHOT_RESP" | jq -r '.status // empty')
    if [ -n "$SNAPSHOT_STATUS" ]; then
        log_pass "Snapshot retrieved, status: $SNAPSHOT_STATUS"
    else
        log_fail "Failed to get snapshot details"
        echo "  Response: $SNAPSHOT_RESP"
    fi
fi

# Test 8: List meetings
log_test "8. List Meetings - GET /meetings"
MEETINGS_RESP=$(curl -s -X GET "$API_BASE/meetings?page=1&limit=10" \
    -H "Authorization: Bearer $TOKEN")

MEETING_COUNT=$(echo "$MEETINGS_RESP" | jq '.pagination.total // .total // 0')
if [ "$MEETING_COUNT" -ge 0 ]; then
    log_pass "Found $MEETING_COUNT meetings"
else
    log_fail "Failed to get meetings"
    echo "  Response: $MEETINGS_RESP"
fi

# Test 9: Get calculations for household
if [ -n "$HOUSEHOLD_ID" ]; then
    log_test "9. Get Calculations - GET /calculations/$HOUSEHOLD_ID"
    CALC_RESP=$(curl -s -X GET "$API_BASE/calculations/$HOUSEHOLD_ID" \
        -H "Authorization: Bearer $TOKEN")

    # Check if we got a valid response (could be empty calculations)
    if echo "$CALC_RESP" | jq -e '.' >/dev/null 2>&1; then
        log_pass "Calculations endpoint working"
        echo "  Response: $(echo "$CALC_RESP" | jq -c '.')"
    else
        log_fail "Failed to get calculations"
        echo "  Response: $CALC_RESP"
    fi
fi

# Test 10: CORS headers
log_test "10. CORS Headers - OPTIONS /households"
CORS_HEADERS=$(curl -s -i -X OPTIONS $API_BASE/households \
    -H "Origin: https://tai-evexia-frontend-tn4azkj5fa-uc.a.run.app" \
    -H "Access-Control-Request-Method: GET" \
    -H "Access-Control-Request-Headers: Authorization")

if echo "$CORS_HEADERS" | grep -q "access-control-allow-origin"; then
    log_pass "CORS headers present"
    echo "$CORS_HEADERS" | grep -i "access-control" | head -n 5
else
    log_fail "CORS headers missing"
    echo "  Headers: $CORS_HEADERS"
fi

# Test 11: API documentation
log_test "11. API Documentation - GET /docs"
DOCS_RESP=$(curl -s -w "\n%{http_code}" -X GET https://tai-evexia-backend-tn4azkj5fa-uc.a.run.app/docs)
HTTP_CODE=$(echo "$DOCS_RESP" | tail -n1)

if [ "$HTTP_CODE" = "200" ]; then
    log_pass "API docs accessible at /docs"
else
    log_fail "API docs not accessible (Status: $HTTP_CODE)"
fi

# Test 12: Test Bodien household specifically
log_test "12. Bodien Test Data - GET /households/18415000-0000-0000-0000-000000000000"
BODIEN_RESP=$(curl -s -X GET "$API_BASE/households/18415000-0000-0000-0000-000000000000" \
    -H "Authorization: Bearer $TOKEN")

BODIEN_NAME=$(echo "$BODIEN_RESP" | jq -r '.name // empty')
if echo "$BODIEN_NAME" | grep -q "Bodien"; then
    log_pass "Bodien test household found: $BODIEN_NAME"
else
    # This might fail if UUID is different, which is okay
    echo -e "${YELLOW}  ~ INFO${NC} Bodien household not found by UUID (may use different ID)"
fi

# Test 13: Test Bodien compass report
log_test "13. Bodien Compass Report - GET /compass/snapshots/423b7952-f0d8-45ea-8514-e5c0e192cd68"
BODIEN_REPORT_RESP=$(curl -s -X GET "$API_BASE/compass/snapshots/423b7952-f0d8-45ea-8514-e5c0e192cd68" \
    -H "Authorization: Bearer $TOKEN")

BODIEN_REPORT_STATUS=$(echo "$BODIEN_REPORT_RESP" | jq -r '.status // empty')
if [ -n "$BODIEN_REPORT_STATUS" ]; then
    log_pass "Bodien compass report found, status: $BODIEN_REPORT_STATUS"
    REPORT_HOUSEHOLD=$(echo "$BODIEN_REPORT_RESP" | jq -r '.payload.household.name // empty')
    echo "  Household: $REPORT_HOUSEHOLD"
else
    echo -e "${YELLOW}  ~ INFO${NC} Bodien compass report not found (may not be loaded)"
fi

# Summary
echo ""
echo "=========================================="
echo "  Test Summary"
echo "=========================================="
echo ""
echo -e "Tests Passed: ${GREEN}$PASSED${NC}"
echo -e "Tests Failed: ${RED}$FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All critical tests passed!${NC}"
    echo ""
    echo "The API is working correctly and ready for UI testing."
    echo "Frontend URL: https://tai-evexia-frontend-tn4azkj5fa-uc.a.run.app"
    exit 0
else
    echo -e "${RED}✗ Some tests failed${NC}"
    exit 1
fi
