#!/bin/bash

# Compass API Swagger Alignment Test Script
# Run this to verify all schemas are properly aligned

echo "🧪 Compass API Swagger Alignment Tests"
echo "========================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

PASSED=0
FAILED=0

# Function to run test
run_test() {
    local test_name=$1
    local test_command=$2
    local expected=$3

    echo -n "Testing: $test_name... "

    result=$(eval "$test_command" 2>&1)

    if echo "$result" | grep -q "$expected"; then
        echo -e "${GREEN}✅ PASS${NC}"
        ((PASSED++))
    else
        echo -e "${RED}❌ FAIL${NC}"
        echo "  Expected to find: $expected"
        echo "  Got: $result"
        ((FAILED++))
    fi
}

# Check if backend is running
echo "Checking backend health..."
if ! curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo -e "${RED}❌ Backend is not running!${NC}"
    echo "Please start with: docker-compose up -d"
    exit 1
fi
echo -e "${GREEN}✅ Backend is running${NC}"
echo ""

# Test 1: Health check
run_test "Health endpoint" \
    "curl -s http://localhost:8000/api/v1/health | jq -r '.status'" \
    "healthy"

# Test 2: Create compass
echo ""
echo "Creating test compass..."
COMPASS_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/compass \
    -H "Content-Type: application/json" \
    -d '{"activityId": "108722"}')

COMPASS_ID=$(echo "$COMPASS_RESPONSE" | jq -r '.id')

if [ "$COMPASS_ID" != "null" ] && [ -n "$COMPASS_ID" ]; then
    echo -e "${GREEN}✅ Compass created: $COMPASS_ID${NC}"
else
    echo -e "${RED}❌ Failed to create compass${NC}"
    echo "$COMPASS_RESPONSE"
    exit 1
fi

# Test 3: Client email field
run_test "Client email field exists" \
    "echo '$COMPASS_RESPONSE' | jq -r '.household.clients[0] | has(\"email\")'" \
    "true"

# Test 4: Client phone field
run_test "Client phone field exists" \
    "echo '$COMPASS_RESPONSE' | jq -r '.household.clients[0] | has(\"phone\")'" \
    "true"

# Test 5: Household contactInfo
run_test "Household contactInfo exists" \
    "echo '$COMPASS_RESPONSE' | jq -r '.household | has(\"contactInfo\")'" \
    "true"

# Test 6: ContactInfo phone
run_test "ContactInfo has phone" \
    "echo '$COMPASS_RESPONSE' | jq -r '.household.contactInfo | has(\"phone\")'" \
    "true"

# Test 7: ContactInfo email
run_test "ContactInfo has email" \
    "echo '$COMPASS_RESPONSE' | jq -r '.household.contactInfo | has(\"email\")'" \
    "true"

# Test 8: Phase 2 field - maritalStatus
run_test "Household maritalStatus field exists" \
    "echo '$COMPASS_RESPONSE' | jq -r '.household | has(\"maritalStatus\")'" \
    "true"

# Test 9: Phase 2 field - gender
run_test "Household gender field exists" \
    "echo '$COMPASS_RESPONSE' | jq -r '.household | has(\"gender\")'" \
    "true"

# Test 10: Phase 2 field - referredBy
run_test "Household referredBy field exists" \
    "echo '$COMPASS_RESPONSE' | jq -r '.household | has(\"referredBy\")'" \
    "true"

# Test 11: Phase 2 field - servicingAdvisor
run_test "Household servicingAdvisor field exists" \
    "echo '$COMPASS_RESPONSE' | jq -r '.household | has(\"servicingAdvisor\")'" \
    "true"

# Test 12: Phase 2 field - writingAdvisor
run_test "Household writingAdvisor field exists" \
    "echo '$COMPASS_RESPONSE' | jq -r '.household | has(\"writingAdvisor\")'" \
    "true"

# Test 13: ContactInfo does NOT contain maritalStatus (should be at household level)
run_test "ContactInfo does NOT have maritalStatus (correct structure)" \
    "echo '$COMPASS_RESPONSE' | jq -r '.household.contactInfo | has(\"maritalStatus\")'" \
    "false"

# Test 14: PATCH with Phase 2 fields
echo ""
echo "Testing PATCH with Phase 2 fields..."
PATCH_RESPONSE=$(curl -s -X PATCH "http://localhost:8000/api/v1/compass/$COMPASS_ID" \
    -H "Content-Type: application/json" \
    -d '{
        "household": {
            "maritalStatus": "Married",
            "servicingAdvisor": "Test Advisor"
        }
    }')

run_test "PATCH updates Phase 2 fields" \
    "echo '$PATCH_RESPONSE' | jq -r '.household.maritalStatus'" \
    "Married"

# Test 15: Excel export
echo ""
echo "Testing Excel export..."
EXCEL_FILE="/tmp/test_compass_$COMPASS_ID.xlsx"
HTTP_STATUS=$(curl -s -w "%{http_code}" -o "$EXCEL_FILE" \
    "http://localhost:8000/api/v1/compass/$COMPASS_ID/excel")

if [ "$HTTP_STATUS" = "200" ] && [ -f "$EXCEL_FILE" ]; then
    FILE_SIZE=$(stat -f%z "$EXCEL_FILE" 2>/dev/null || stat -c%s "$EXCEL_FILE" 2>/dev/null)
    if [ "$FILE_SIZE" -gt 1000 ]; then
        echo -e "${GREEN}✅ PASS${NC} - Excel export generated (${FILE_SIZE} bytes)"
        ((PASSED++))
    else
        echo -e "${RED}❌ FAIL${NC} - Excel file too small"
        ((FAILED++))
    fi
else
    echo -e "${RED}❌ FAIL${NC} - Excel export failed (HTTP $HTTP_STATUS)"
    ((FAILED++))
fi

# Test 16: OpenAPI docs
echo ""
echo "Testing OpenAPI documentation..."
OPENAPI_RESPONSE=$(curl -s http://localhost:8000/openapi.json)

run_test "OpenAPI includes Client email field" \
    "echo '$OPENAPI_RESPONSE' | jq -r '.components.schemas.ClientResponse.properties | has(\"email\")'" \
    "true"

run_test "OpenAPI includes Household maritalStatus" \
    "echo '$OPENAPI_RESPONSE' | jq -r '.components.schemas.HouseholdResponse.properties | has(\"marital_status\")'" \
    "true"

# Summary
echo ""
echo "========================================"
echo "📊 Test Summary"
echo "========================================"
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}🎉 All tests passed! Swagger alignment is complete.${NC}"
    exit 0
else
    echo -e "${RED}⚠️  Some tests failed. Please review the output above.${NC}"
    exit 1
fi
