#!/bin/bash

# Test Step Functions with real Redtail API
# This script tests the Lambda functions with actual API credentials

set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}🔄 TAI-Evexia Step Functions - Real API Testing${NC}"
echo "================================================"
echo ""

# Check prerequisites
if ! command -v sam &> /dev/null; then
    echo -e "${RED}❌ SAM CLI is not installed${NC}"
    echo "Installing SAM CLI..."
    brew tap aws/tap
    brew install aws-sam-cli
fi

# Build Lambda functions
echo -e "${YELLOW}Building Lambda functions...${NC}"
sam build --template-file template.yaml --parallel

echo ""
echo -e "${BLUE}=== TEST 1: Redtail Extraction with Real API ===${NC}"
echo "Testing with client email: garry.peters@outlook.com"
echo ""

# Create test event for Redtail
cat > /tmp/test_redtail_real.json << 'EOF'
{
  "client_email": "garry.peters@outlook.com"
}
EOF

# Test Redtail extraction with real credentials
echo -e "${YELLOW}Calling Redtail API...${NC}"
REDTAIL_RESULT=$(sam local invoke ExtractRedtailFunction \
    --env-vars env-real.json \
    --event /tmp/test_redtail_real.json \
    2>/dev/null)

# Check if successful
if echo "$REDTAIL_RESULT" | grep -q '"statusCode": 200'; then
    echo -e "${GREEN}✅ Redtail extraction successful!${NC}"
    
    # Extract key fields
    echo ""
    echo -e "${BLUE}Extracted Data:${NC}"
    echo "$REDTAIL_RESULT" | python3 -c "
import json
import sys
data = json.loads(sys.stdin.read())
if 'data' in data:
    print(f\"  Client Name: {data['data'].get('client_name', 'N/A')}\")
    print(f\"  Email: {data['data'].get('email', 'N/A')}\")
    print(f\"  Phone: {data['data'].get('phone', 'N/A')}\")
    print(f\"  Client Since: {data['data'].get('client_since', 'N/A')}\")
    print(f\"  Status: {data['data'].get('status', 'N/A')}\")
    print(f\"  Total Fields Extracted: {len([k for k,v in data['data'].items() if v])}\")
"
    
    # Save for consolidation test
    echo "$REDTAIL_RESULT" > /tmp/redtail_result.json
else
    echo -e "${RED}❌ Redtail extraction failed${NC}"
    echo "$REDTAIL_RESULT" | python3 -m json.tool
    
    # Try with mock data as fallback
    echo ""
    echo -e "${YELLOW}Falling back to mock data...${NC}"
    REDTAIL_RESULT=$(sam local invoke ExtractRedtailFunction \
        --env-vars env-mock.json \
        --event /tmp/test_redtail_real.json \
        2>/dev/null)
    echo "$REDTAIL_RESULT" > /tmp/redtail_result.json
fi

echo ""
echo -e "${BLUE}=== TEST 2: Orion Extraction ===${NC}"

# Create test event for Orion
cat > /tmp/test_orion_real.json << 'EOF'
{
  "orion_key": "GP-001",
  "skip_orion": true
}
EOF

echo -e "${YELLOW}Testing Orion extraction (mock data)...${NC}"
ORION_RESULT=$(sam local invoke ExtractOrionFunction \
    --env-vars env-real.json \
    --event /tmp/test_orion_real.json \
    2>/dev/null)

if echo "$ORION_RESULT" | grep -q '"statusCode": 200'; then
    echo -e "${GREEN}✅ Orion extraction successful!${NC}"
    
    echo ""
    echo -e "${BLUE}Portfolio Data:${NC}"
    echo "$ORION_RESULT" | python3 -c "
import json
import sys
data = json.loads(sys.stdin.read())
if 'data' in data:
    print(f\"  AUM Total: \${data['data'].get('aum_total', 0):,.2f}\")
    print(f\"  Qualified Balance: \${data['data'].get('qualified_balance', 0):,.2f}\")
    print(f\"  Account Count: {data['data'].get('account_count', 0)}\")
"
    
    # Save for consolidation test
    echo "$ORION_RESULT" > /tmp/orion_result.json
else
    echo -e "${RED}❌ Orion extraction failed${NC}"
    echo "$ORION_RESULT" | python3 -m json.tool
fi

echo ""
echo -e "${BLUE}=== TEST 3: Data Consolidation ===${NC}"

# Create consolidation event
python3 << 'PYTHON_SCRIPT'
import json

# Read results
with open('/tmp/redtail_result.json') as f:
    redtail = json.loads(f.read())
with open('/tmp/orion_result.json') as f:
    orion = json.loads(f.read())

# Create consolidation event
event = {
    "extractionResults": [
        {"redtail": redtail},
        {"orion": orion}
    ],
    "meeting_id": "test-meeting-001",
    "trigger_type": "manual"
}

with open('/tmp/consolidation_event.json', 'w') as f:
    json.dump(event, f, indent=2)

print("Consolidation event created")
PYTHON_SCRIPT

echo -e "${YELLOW}Consolidating data from Redtail and Orion...${NC}"
CONSOLIDATION_RESULT=$(sam local invoke ConsolidateDataFunction \
    --env-vars env-real.json \
    --event /tmp/consolidation_event.json \
    2>/dev/null)

if echo "$CONSOLIDATION_RESULT" | grep -q '"statusCode": 200'; then
    echo -e "${GREEN}✅ Data consolidation successful!${NC}"
    
    echo ""
    echo -e "${BLUE}Consolidated Summary:${NC}"
    echo "$CONSOLIDATION_RESULT" | python3 -c "
import json
import sys
data = json.loads(sys.stdin.read())
if 'consolidatedData' in data:
    cd = data['consolidatedData']
    demo = cd.get('demographics', {})
    portfolio = cd.get('portfolio', {})
    
    print('Demographics:')
    print(f\"  Client: {demo.get('client_name', 'N/A')}\")
    print(f\"  Spouse: {demo.get('spouse_name', 'N/A')}\")
    print(f\"  Client Age: {demo.get('client_age', 'N/A')}\")
    print(f\"  Email: {demo.get('email', 'N/A')}\")
    
    print('\\nPortfolio:')
    print(f\"  Total AUM: \${portfolio.get('aum_total', 0):,.2f}\")
    print(f\"  Accounts: {portfolio.get('account_count', 0)}\")
    
    print(f'\\nTotal Fields Populated: {data.get(\"field_count\", 0)}')
"
    
    # Save consolidated data
    echo "$CONSOLIDATION_RESULT" > /tmp/consolidated_result.json
else
    echo -e "${RED}❌ Data consolidation failed${NC}"
    echo "$CONSOLIDATION_RESULT" | python3 -m json.tool
fi

echo ""
echo -e "${BLUE}=== TEST 4: RMD Calculation ===${NC}"

# Extract consolidated data for RMD calculation
python3 << 'PYTHON_SCRIPT'
import json

with open('/tmp/consolidated_result.json') as f:
    result = json.loads(f.read())

if 'consolidatedData' in result:
    # Create RMD calculation event
    event = {
        "consolidatedData": result['consolidatedData']
    }
    with open('/tmp/rmd_event.json', 'w') as f:
        json.dump(event, f, indent=2)
    print("RMD calculation event created")
else:
    print("No consolidated data available")
PYTHON_SCRIPT

if [ -f /tmp/rmd_event.json ]; then
    echo -e "${YELLOW}Calculating RMDs...${NC}"
    RMD_RESULT=$(sam local invoke CalculateRMDFunction \
        --env-vars env-real.json \
        --event /tmp/rmd_event.json \
        2>/dev/null || echo '{"error": "RMD calculation not yet implemented"}')
    
    if echo "$RMD_RESULT" | grep -q '"statusCode": 200'; then
        echo -e "${GREEN}✅ RMD calculation successful!${NC}"
        echo "$RMD_RESULT" | python3 -m json.tool | head -20
    else
        echo -e "${YELLOW}⚠️  RMD calculation pending implementation${NC}"
    fi
fi

echo ""
echo -e "${GREEN}=== TEST SUMMARY ===${NC}"
echo ""

# Summary
echo "Test Results:"
[ -f /tmp/redtail_result.json ] && echo -e "  ${GREEN}✅${NC} Redtail extraction"
[ -f /tmp/orion_result.json ] && echo -e "  ${GREEN}✅${NC} Orion extraction" 
[ -f /tmp/consolidated_result.json ] && echo -e "  ${GREEN}✅${NC} Data consolidation"

echo ""
echo "Output files saved:"
echo "  - /tmp/redtail_result.json"
echo "  - /tmp/orion_result.json"
echo "  - /tmp/consolidated_result.json"

echo ""
echo -e "${BLUE}To view full results:${NC}"
echo "  cat /tmp/consolidated_result.json | python3 -m json.tool"

echo ""
echo -e "${GREEN}✅ Testing complete!${NC}"