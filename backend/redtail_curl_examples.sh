#!/bin/bash

###############################################################################
# Redtail API - Quick Curl Examples
###############################################################################

# Set your API key
REDTAIL_API_KEY="${REDTAIL_API_KEY:-your-api-key-here}"
BASE_URL="https://api.redtailtechnology.com/crm/v1"

echo "Redtail API Quick Curl Commands"
echo "================================"
echo ""
echo "Set your API key first:"
echo "  export REDTAIL_API_KEY='your-api-key-here'"
echo ""

# Example 1: Fetch activities by contact ID
cat << 'EOF'

# 1. Fetch Activities by Contact ID
# ----------------------------------
curl --location -g "${BASE_URL}/activities?contact_id=12345&start_date=2024-01-01&end_date=2025-12-31" \
  --header "Authorization: ${REDTAIL_API_KEY}" \
  --header "include: attendees, linked_contacts, activity_associations, permissions, note_associations" \
  --header "Accept: application/json"

EOF

# Example 2: Fetch activities by date range only
cat << 'EOF'

# 2. Fetch All Activities in Date Range
# --------------------------------------
curl --location -g "${BASE_URL}/activities?start_date=2024-01-01&end_date=2024-12-31" \
  --header "Authorization: ${REDTAIL_API_KEY}" \
  --header "include: attendees, linked_contacts" \
  --header "Accept: application/json"

EOF

# Example 3: Fetch activities updated since date
cat << 'EOF'

# 3. Fetch Recently Updated Activities
# -------------------------------------
curl --location -g "${BASE_URL}/activities?updated_since=2025-01-01T00:00:00.000Z" \
  --header "Authorization: ${REDTAIL_API_KEY}" \
  --header "include: attendees, linked_contacts" \
  --header "Accept: application/json"

EOF

# Example 4: Fetch single activity by ID
cat << 'EOF'

# 4. Fetch Single Activity by ID
# -------------------------------
curl --location "${BASE_URL}/activities/107885" \
  --header "Authorization: ${REDTAIL_API_KEY}" \
  --header "include: attendees, linked_contacts, activity_associations" \
  --header "Accept: application/json"

EOF

# Example 5: Pretty print with jq
cat << 'EOF'

# 5. Pretty Print Response with jq
# ---------------------------------
curl --location -g "${BASE_URL}/activities?contact_id=12345&start_date=2024-01-01&end_date=2024-12-31" \
  --header "Authorization: ${REDTAIL_API_KEY}" \
  --header "include: attendees, linked_contacts" \
  --header "Accept: application/json" \
  | jq '.'

EOF

echo ""
echo "================================"
echo "Copy and paste any example above, replacing:"
echo "  - \${REDTAIL_API_KEY} with your actual key"
echo "  - contact_id, dates, or activity_id as needed"
echo ""
