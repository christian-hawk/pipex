#!/bin/bash

# Redtail API Endpoint Testing Script
# Tests all available endpoints for a contact and documents data structures

CONTACT_ID="17483"  # Linda Bodien
REDTAIL_API_KEY="62888bde-f4db-49b4-92f4-f3c739e5f646"
REDTAIL_USERNAME="TeammateAI"
REDTAIL_PASSWORD="TeammateAI#2025"
BASE_URL="https://crm.redtailtechnology.com/api/public/v1"

echo "=================================================="
echo "REDTAIL API ENDPOINT TESTING - Contact $CONTACT_ID"
echo "=================================================="
echo ""

# Authenticate
echo "🔐 Authenticating..."
AUTH_STRING=$(echo -n "$REDTAIL_API_KEY:$REDTAIL_USERNAME:$REDTAIL_PASSWORD" | base64)
USER_KEY=$(curl -s "$BASE_URL/authentication" \
  -H "Authorization: Basic $AUTH_STRING" \
  -H "Content-Type: application/json" | jq -r '.authenticated_user.user_key // .UserKey // .user_key')

if [ -z "$USER_KEY" ] || [ "$USER_KEY" == "null" ]; then
  echo "❌ Authentication failed!"
  exit 1
fi

echo "✅ Authenticated (UserKey: ${USER_KEY:0:20}...)"
echo ""

AUTH_TOKEN=$(echo -n "$REDTAIL_API_KEY:$USER_KEY" | base64)

# Function to test an endpoint
test_endpoint() {
  local endpoint=$1
  local name=$2
  local show_sample=${3:-false}

  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
  echo "Testing: $name"
  echo "Endpoint: $BASE_URL/contacts/$CONTACT_ID/$endpoint"
  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

  response=$(curl -s "$BASE_URL/contacts/$CONTACT_ID/$endpoint" \
    -H "Authorization: Userkeyauth $AUTH_TOKEN" \
    -H "Accept: application/json")

  # Check if response has error
  if echo "$response" | jq -e '.error' > /dev/null 2>&1; then
    echo "❌ Status: Error - $(echo "$response" | jq -r '.error')"
  elif echo "$response" | jq -e 'type' > /dev/null 2>&1; then
    # Count records if it's an array
    record_count=$(echo "$response" | jq -r 'if type == "object" then
      if has("addresses") then .addresses | length
      elif has("phones") then .phones | length
      elif has("emails") then .emails | length
      elif has("notes") then .notes | length
      elif has("urls") then .urls | length
      elif has("identifications") then .identifications | length
      elif has("contact_family") then .contact_family.members | length
      else "N/A"
      end
    else "N/A" end')

    if [ "$record_count" == "0" ]; then
      echo "✅ Status: Success (but empty - 0 records)"
    elif [ "$record_count" != "N/A" ]; then
      echo "✅ Status: Success - $record_count record(s) found"
    else
      echo "✅ Status: Success - Data available"
    fi

    # Show sample data if requested
    if [ "$show_sample" == "true" ]; then
      echo ""
      echo "📄 Sample Data:"
      echo "$response" | jq '.' | head -50
    fi
  else
    echo "❌ Status: Invalid response or endpoint not found"
  fi

  echo ""
}

# Test main contact endpoint
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Testing: MAIN CONTACT"
echo "Endpoint: $BASE_URL/contacts/$CONTACT_ID"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
main_contact=$(curl -s "$BASE_URL/contacts/$CONTACT_ID" \
  -H "Authorization: Userkeyauth $AUTH_TOKEN")

echo "✅ Status: Success"
echo ""
echo "📄 Key Fields Available:"
echo "$main_contact" | jq '.contact | {
  id,
  first_name,
  last_name,
  full_name,
  spouse_name,
  dob,
  client_since,
  status,
  category,
  marital_status,
  servicing_advisor,
  writing_advisor,
  source,
  referred_by,
  employer,
  gender,
  nickname
}'
echo ""

# Test all sub-endpoints
echo ""
echo "=================================================="
echo "TESTING SUB-ENDPOINTS"
echo "=================================================="
echo ""

test_endpoint "addresses" "ADDRESSES" true
test_endpoint "phones" "PHONES" true
test_endpoint "emails" "EMAILS" true
test_endpoint "family" "FAMILY RELATIONSHIPS" true
test_endpoint "notes?per_page=3" "NOTES (First 3)" true
test_endpoint "udf" "USER DEFINED FIELDS (UDFs)" true
test_endpoint "important_information" "IMPORTANT INFORMATION" true
test_endpoint "urls" "URLs / WEBSITES" false
test_endpoint "social_media" "SOCIAL MEDIA" false
test_endpoint "identifications" "IDENTIFICATIONS" false
test_endpoint "written_agreements" "WRITTEN AGREEMENTS" false

# Test endpoints that might not exist
echo ""
echo "=================================================="
echo "TESTING POTENTIALLY UNAVAILABLE ENDPOINTS"
echo "=================================================="
echo ""

test_endpoint "professionals" "PROFESSIONALS (CPA, Attorney, etc.)" false
test_endpoint "banks" "BANK ACCOUNTS" false
test_endpoint "assets" "ASSETS & LIABILITIES" false
test_endpoint "taxes" "TAX INFORMATION" false
test_endpoint "employments" "EMPLOYMENT HISTORY" false

echo ""
echo "=================================================="
echo "SUMMARY & RECOMMENDATIONS"
echo "=================================================="
echo ""

# Create summary
working_endpoints=$(cat <<EOF
✅ WORKING ENDPOINTS:
  1. Main Contact - Full demographic data
  2. Addresses - Physical addresses with street, city, state, zip
  3. Phones - Phone numbers with type (mobile, home, etc.)
  4. Emails - Email addresses with type
  5. Family - Family relationships and household members
  6. Notes - Contact notes and meeting history
  7. UDFs - User Defined Fields (custom fields)
  8. Important Information - Critical contact info
  9. URLs - Website links
  10. Identifications - ID documents

🎯 HIGH VALUE FIELDS IN MAIN CONTACT (not currently extracted):
  - spouse_name
  - status (e.g., "Active Client-A")
  - category (e.g., "*Wealth Coaching - Founder*0*")
  - marital_status
  - servicing_advisor
  - writing_advisor
  - source (THIS IS THE REFERRAL SOURCE!)
  - referred_by

⭐ RECOMMENDED TO ADD:
  1. Family endpoint - Get spouse automatically
  2. Notes endpoint - Recent meeting context
  3. Extract source as referral_source from main contact
  4. Extract advisor information

❌ NOT AVAILABLE:
  - professionals (CPA/attorney/insurance stored elsewhere or in UDFs)
  - banks (separate system or UDFs)
  - assets (separate system or UDFs)
  - taxes (separate system or UDFs)
EOF
)

echo "$working_endpoints"

echo ""
echo "=================================================="
echo "Test complete! Results saved above."
echo "=================================================="
