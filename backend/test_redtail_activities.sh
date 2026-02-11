#!/bin/bash

###############################################################################
# Redtail API - Fetch Activities by Contact
# Tests GET /activities endpoint
###############################################################################

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "================================================================================"
echo "REDTAIL API - ACTIVITIES TEST"
echo "================================================================================"
echo ""

# Configuration
REDTAIL_BASE_URL="${REDTAIL_BASE_URL:-https://api.redtailtechnology.com/crm/v1}"
REDTAIL_API_KEY="${REDTAIL_API_KEY}"

# Check if API key is set
if [ -z "$REDTAIL_API_KEY" ]; then
    echo -e "${RED}❌ ERROR: REDTAIL_API_KEY not set${NC}"
    echo ""
    echo "Please set your Redtail API key:"
    echo "  export REDTAIL_API_KEY='your-api-key-here'"
    echo ""
    echo "Or run with:"
    echo "  REDTAIL_API_KEY='your-key' ./test_redtail_activities.sh"
    echo ""
    exit 1
fi

echo -e "${GREEN}✅ API Key loaded${NC}"
echo "   Preview: ${REDTAIL_API_KEY:0:20}..."
echo ""

# Test parameters
CONTACT_ID="${1:-}"  # First argument or prompt
START_DATE="${2:-2024-01-01}"
END_DATE="${3:-2025-12-31}"

if [ -z "$CONTACT_ID" ]; then
    echo -e "${YELLOW}📋 Contact ID not provided${NC}"
    echo ""
    echo "Usage: $0 <contact_id> [start_date] [end_date]"
    echo ""
    echo "Examples:"
    echo "  $0 12345                           # Fetch all activities for contact 12345"
    echo "  $0 12345 2024-01-01 2024-12-31    # With date range"
    echo ""
    read -p "Enter Contact ID: " CONTACT_ID

    if [ -z "$CONTACT_ID" ]; then
        echo -e "${RED}❌ Contact ID required${NC}"
        exit 1
    fi
fi

echo -e "${BLUE}📋 Request Parameters:${NC}"
echo "   Contact ID: $CONTACT_ID"
echo "   Start Date: $START_DATE"
echo "   End Date:   $END_DATE"
echo ""

# Build URL
URL="${REDTAIL_BASE_URL}/activities?contact_id=${CONTACT_ID}&start_date=${START_DATE}&end_date=${END_DATE}"

echo "================================================================================"
echo -e "${BLUE}TEST 1: Fetch Activities by Contact${NC}"
echo "================================================================================"
echo ""
echo "Endpoint: GET /activities"
echo "URL: $URL"
echo ""

# Make request
echo "Sending request..."
echo ""

RESPONSE=$(curl -s -w "\n%{http_code}" --location -g "$URL" \
  --header "Authorization: $REDTAIL_API_KEY" \
  --header "include: attendees, linked_contacts, activity_associations, permissions, note_associations" \
  --header "Accept: application/json")

# Extract HTTP code (last line)
HTTP_CODE=$(echo "$RESPONSE" | tail -n 1)
# Extract body (everything except last line)
BODY=$(echo "$RESPONSE" | sed '$d')

echo "================================================================================"
echo -e "${BLUE}RESPONSE${NC}"
echo "================================================================================"
echo ""
echo "HTTP Status: $HTTP_CODE"
echo ""

if [ "$HTTP_CODE" -eq 200 ]; then
    echo -e "${GREEN}✅ SUCCESS${NC}"
    echo ""

    # Pretty print JSON if jq is available
    if command -v jq &> /dev/null; then
        echo "Response Body (formatted):"
        echo "-------------------------------------------------------------------------------"
        echo "$BODY" | jq '.'

        # Show activity count
        ACTIVITY_COUNT=$(echo "$BODY" | jq '. | length' 2>/dev/null || echo "0")
        echo ""
        echo "================================================================================"
        echo -e "${GREEN}📊 SUMMARY${NC}"
        echo "================================================================================"
        echo "  Activities Found: $ACTIVITY_COUNT"

        if [ "$ACTIVITY_COUNT" -gt 0 ]; then
            echo ""
            echo "First Activity:"
            echo "$BODY" | jq '.[0]' 2>/dev/null
        fi
    else
        echo "Response Body:"
        echo "-------------------------------------------------------------------------------"
        echo "$BODY"
        echo ""
        echo -e "${YELLOW}💡 Tip: Install 'jq' for prettier JSON output${NC}"
        echo "   brew install jq"
    fi
else
    echo -e "${RED}❌ REQUEST FAILED${NC}"
    echo ""
    echo "Response Body:"
    echo "-------------------------------------------------------------------------------"
    echo "$BODY"
fi

echo ""
echo "================================================================================"

# Additional test: Fetch by activity ID if we found activities
if [ "$HTTP_CODE" -eq 200 ] && command -v jq &> /dev/null; then
    ACTIVITY_COUNT=$(echo "$BODY" | jq '. | length' 2>/dev/null || echo "0")

    if [ "$ACTIVITY_COUNT" -gt 0 ]; then
        ACTIVITY_ID=$(echo "$BODY" | jq -r '.[0].id' 2>/dev/null)

        if [ ! -z "$ACTIVITY_ID" ] && [ "$ACTIVITY_ID" != "null" ]; then
            echo ""
            echo "================================================================================"
            echo -e "${BLUE}TEST 2: Fetch Single Activity Details${NC}"
            echo "================================================================================"
            echo ""
            echo "Activity ID: $ACTIVITY_ID"
            echo ""

            DETAIL_URL="${REDTAIL_BASE_URL}/activities/${ACTIVITY_ID}"
            echo "URL: $DETAIL_URL"
            echo ""
            echo "Sending request..."

            DETAIL_RESPONSE=$(curl -s -w "\n%{http_code}" --location "$DETAIL_URL" \
              --header "Authorization: $REDTAIL_API_KEY" \
              --header "include: attendees, linked_contacts, activity_associations, permissions, note_associations" \
              --header "Accept: application/json")

            DETAIL_HTTP_CODE=$(echo "$DETAIL_RESPONSE" | tail -n 1)
            DETAIL_BODY=$(echo "$DETAIL_RESPONSE" | sed '$d')

            echo ""
            echo "HTTP Status: $DETAIL_HTTP_CODE"
            echo ""

            if [ "$DETAIL_HTTP_CODE" -eq 200 ]; then
                echo -e "${GREEN}✅ SUCCESS${NC}"
                echo ""
                echo "Activity Details:"
                echo "-------------------------------------------------------------------------------"
                echo "$DETAIL_BODY" | jq '.'
            else
                echo -e "${RED}❌ REQUEST FAILED${NC}"
                echo ""
                echo "$DETAIL_BODY"
            fi

            echo ""
            echo "================================================================================"
        fi
    fi
fi

echo ""
if [ "$HTTP_CODE" -eq 200 ]; then
    echo -e "${GREEN}✅ TEST COMPLETED SUCCESSFULLY${NC}"
    exit 0
else
    echo -e "${RED}❌ TEST FAILED${NC}"
    exit 1
fi
