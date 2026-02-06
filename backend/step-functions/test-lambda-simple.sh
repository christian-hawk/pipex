#!/bin/bash

# Simple Lambda testing script without Step Functions
# This tests individual Lambda functions locally using SAM

set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${GREEN}🧪 Simple Lambda Function Testing${NC}"
echo "=================================="
echo ""

# Check if SAM is installed
if ! command -v sam &> /dev/null; then
    echo "Installing SAM CLI..."
    brew tap aws/tap
    brew install aws-sam-cli
fi

# Build the Lambda functions
echo -e "${YELLOW}Building Lambda functions...${NC}"
sam build --template-file template.yaml

# Test Redtail extraction with mock data
echo -e "${BLUE}Testing Redtail extraction (mock data)...${NC}"
echo '{"client_id": "17796", "client_email": "garry.peters@outlook.com"}' | \
    sam local invoke ExtractRedtailFunction \
    --env-vars env-mock.json \
    --event - | \
    python3 -m json.tool

echo ""
echo -e "${BLUE}Testing Orion extraction (mock data)...${NC}"
echo '{"orion_key": "GP-001", "skip_orion": true}' | \
    sam local invoke ExtractOrionFunction \
    --env-vars env-mock.json \
    --event - | \
    python3 -m json.tool

echo ""
echo -e "${BLUE}Testing Data Consolidation...${NC}"
cat > /tmp/consolidation_event.json << 'EOF'
{
  "extractionResults": [
    {
      "redtail": {
        "statusCode": 200,
        "data": {
          "client_name": "Garry Peters",
          "spouse_name": "Kathy Peters",
          "client_dob": "1953-08-27",
          "spouse_dob": "1957-04-02"
        }
      }
    },
    {
      "orion": {
        "statusCode": 200,
        "data": {
          "aum_total": 1062570,
          "accounts": [
            {
              "account_id": "IRA-001",
              "account_name": "Garry Peters IRA",
              "balance": 847230,
              "qualified": true
            }
          ]
        }
      }
    }
  ],
  "meeting_id": "test-001"
}
EOF

sam local invoke ConsolidateDataFunction \
    --env-vars env-mock.json \
    --event /tmp/consolidation_event.json | \
    python3 -m json.tool

echo ""
echo -e "${GREEN}✅ Lambda function tests complete!${NC}"
echo ""
echo "To test with real APIs:"
echo "  1. Update credentials in env.json"
echo "  2. Remove 'USE_MOCK_DATA' from environment"
echo "  3. Run: sam local invoke ExtractRedtailFunction --event events/test_redtail.json"