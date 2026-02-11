#!/bin/bash

# Get credentials from .env
source .env

# Authenticate and get user key
echo "1. Authenticating with Redtail..."
AUTH_RESPONSE=$(curl -s -X GET \
  "https://crm.redtailtechnology.com/api/public/v1/authentication" \
  -H "Authorization: Basic $(echo -n "${REDTAIL_API_KEY}:${REDTAIL_USERNAME}:${REDTAIL_PASSWORD}" | base64)")

USER_KEY=$(echo "$AUTH_RESPONSE" | jq -r '.authenticated_user.user_key // .user_key // .UserKey')
echo "User Key: ${USER_KEY:0:20}..."

# Test UDF endpoint
echo -e "\n2. Fetching UDF fields for contact 17452..."
curl -s -X GET \
  "https://crm.redtailtechnology.com/api/public/v1/contacts/17452/udfs" \
  -H "Authorization: Userkeyauth $(echo -n "${REDTAIL_API_KEY}:${USER_KEY}" | base64)" \
  -H "Content-Type: application/json" | jq '.'
