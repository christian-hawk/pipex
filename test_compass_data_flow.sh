#!/bin/bash

# Test script to verify compass data flow for Steps 2 and 3
# Tests: Create compass, load data from Redtail/Orion, update fields, save changes

API_URL="http://localhost:8000/api/v1"
MEETING_ID="108722"
HOUSEHOLD_ID="17452"

echo "======================================"
echo "Testing Compass Data Flow"
echo "======================================"
echo ""

# Step 1: Create a compass (or get existing)
echo "1. Creating/Getting Compass..."
CREATE_RESPONSE=$(curl -s -X POST "${API_URL}/compass" \
  -H "Content-Type: application/json" \
  -d "{\"activityId\": \"${MEETING_ID}\"}")

echo "$CREATE_RESPONSE" | jq '.'
COMPASS_ID=$(echo "$CREATE_RESPONSE" | jq -r '.id // .report_id')
echo "Compass ID: $COMPASS_ID"
echo ""

# Step 2: Get compass data
echo "2. Getting Compass Data..."
GET_RESPONSE=$(curl -s "${API_URL}/compass/${COMPASS_ID}")
echo "$GET_RESPONSE" | jq '.household // .payload.household | keys'
echo ""

# Step 3: Test updating Step 2 fields (Data Validation)
echo "3. Testing Step 2 Field Updates..."
UPDATE_DATA='{
  "household": {
    "clients": [{
      "firstName": "Test",
      "lastName": "Client",
      "dateOfBirth": "1980-01-01",
      "email": "test@example.com"
    }],
    "address": {
      "street": "123 Test St",
      "city": "Test City",
      "state": "CA",
      "zip": "12345"
    }
  }
}'

UPDATE_RESPONSE=$(curl -s -X PATCH "${API_URL}/compass/${COMPASS_ID}/fields" \
  -H "Content-Type: application/json" \
  -d "$UPDATE_DATA")

echo "$UPDATE_RESPONSE" | jq '.'
echo ""

# Step 4: Verify data was saved
echo "4. Verifying Data Was Saved..."
VERIFY_RESPONSE=$(curl -s "${API_URL}/compass/${COMPASS_ID}")
echo "$VERIFY_RESPONSE" | jq '.household.clients[0] // .payload.household.clients[0]'
echo ""

# Step 5: Test refresh from Redtail/Orion
echo "5. Testing Refresh from Redtail/Orion..."
REFRESH_RESPONSE=$(curl -s -X POST "${API_URL}/compass/${COMPASS_ID}/refresh")
echo "$REFRESH_RESPONSE" | jq '.'
echo ""

# Step 6: Get updated data after refresh
echo "6. Getting Data After Refresh..."
FINAL_RESPONSE=$(curl -s "${API_URL}/compass/${COMPASS_ID}")
echo "Fields populated from Redtail/Orion:"
echo "$FINAL_RESPONSE" | jq '.household // .payload.household | keys'
echo ""

echo "======================================"
echo "Test Complete!"
echo "======================================"
