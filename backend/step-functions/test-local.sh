#!/bin/bash

# Local testing script for Step Functions and Lambda
# This script sets up a local testing environment without AWS deployment

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
LAMBDA_PORT=3001
STEPFUNCTIONS_PORT=8083
LOCALSTACK_PORT=4566

echo -e "${GREEN}🧪 TAI-Evexia Step Functions Local Testing${NC}"
echo "================================================"
echo ""

# Check prerequisites
check_prerequisites() {
    echo -e "${YELLOW}Checking prerequisites...${NC}"
    
    # Check if Docker is installed
    if ! command -v docker &> /dev/null; then
        echo -e "${RED}❌ Docker is not installed${NC}"
        echo "Please install Docker: https://docs.docker.com/get-docker/"
        exit 1
    fi
    
    # Check if SAM CLI is installed
    if ! command -v sam &> /dev/null; then
        echo -e "${RED}❌ SAM CLI is not installed${NC}"
        echo "Please install SAM CLI: brew tap aws/tap && brew install aws-sam-cli"
        exit 1
    fi
    
    # Check if jq is installed (for JSON parsing)
    if ! command -v jq &> /dev/null; then
        echo -e "${YELLOW}⚠️  jq is not installed, installing...${NC}"
        if [[ "$OSTYPE" == "darwin"* ]]; then
            brew install jq
        else
            sudo apt-get install -y jq
        fi
    fi
    
    echo -e "${GREEN}✅ All prerequisites met${NC}"
}

# Start LocalStack and Step Functions Local
start_local_services() {
    echo -e "${YELLOW}Starting local AWS services...${NC}"
    
    # Stop any existing containers
    docker-compose -f docker-compose.local.yml down 2>/dev/null || true
    
    # Start services
    docker-compose -f docker-compose.local.yml up -d
    
    # Wait for services to be ready
    echo -e "${YELLOW}Waiting for services to start...${NC}"
    sleep 5
    
    # Check if services are running
    if curl -s http://localhost:$STEPFUNCTIONS_PORT > /dev/null; then
        echo -e "${GREEN}✅ Step Functions Local is running on port $STEPFUNCTIONS_PORT${NC}"
    else
        echo -e "${RED}❌ Step Functions Local failed to start${NC}"
        exit 1
    fi
    
    if curl -s http://localhost:$LOCALSTACK_PORT/_localstack/health | grep -q "running"; then
        echo -e "${GREEN}✅ LocalStack is running on port $LOCALSTACK_PORT${NC}"
    else
        echo -e "${RED}❌ LocalStack failed to start${NC}"
        exit 1
    fi
}

# Build Lambda functions
build_lambdas() {
    echo -e "${YELLOW}Building Lambda functions...${NC}"
    
    sam build --template-file template.yaml
    
    echo -e "${GREEN}✅ Lambda functions built${NC}"
}

# Start SAM Local Lambda
start_sam_local() {
    echo -e "${YELLOW}Starting SAM Local Lambda endpoint...${NC}"
    
    # Kill any existing SAM local process
    pkill -f "sam local start-lambda" || true
    
    # Start SAM local in background
    sam local start-lambda \
        --port $LAMBDA_PORT \
        --env-vars env.json \
        --docker-network compass-network \
        > sam-local.log 2>&1 &
    
    SAM_PID=$!
    echo "SAM Local PID: $SAM_PID"
    
    # Wait for SAM to start
    sleep 5
    
    # Check if SAM is running
    if curl -s http://localhost:$LAMBDA_PORT 2>&1 | grep -q "404"; then
        echo -e "${GREEN}✅ SAM Local Lambda is running on port $LAMBDA_PORT${NC}"
    else
        echo -e "${RED}❌ SAM Local Lambda failed to start${NC}"
        echo "Check sam-local.log for errors"
        exit 1
    fi
}

# Create local secrets
setup_local_secrets() {
    echo -e "${YELLOW}Setting up local secrets...${NC}"
    
    # Create secrets in LocalStack
    aws --endpoint-url=http://localhost:$LOCALSTACK_PORT \
        secretsmanager create-secret \
        --name dev-redtail-credentials \
        --secret-string '{
            "api_key": "62888bde-f4db-49b4-92f4-f3c739e5f646",
            "username": "TeammateAI",
            "password": "TeammateAI#2025"
        }' 2>/dev/null || \
    aws --endpoint-url=http://localhost:$LOCALSTACK_PORT \
        secretsmanager update-secret \
        --secret-id dev-redtail-credentials \
        --secret-string '{
            "api_key": "62888bde-f4db-49b4-92f4-f3c739e5f646",
            "username": "TeammateAI",
            "password": "TeammateAI#2025"
        }'
    
    aws --endpoint-url=http://localhost:$LOCALSTACK_PORT \
        secretsmanager create-secret \
        --name dev-orion-credentials \
        --secret-string '{
            "client_id": "MOCK_CLIENT_ID",
            "client_secret": "MOCK_CLIENT_SECRET"
        }' 2>/dev/null || \
    aws --endpoint-url=http://localhost:$LOCALSTACK_PORT \
        secretsmanager update-secret \
        --secret-id dev-orion-credentials \
        --secret-string '{
            "client_id": "MOCK_CLIENT_ID",
            "client_secret": "MOCK_CLIENT_SECRET"
        }'
    
    echo -e "${GREEN}✅ Local secrets created${NC}"
}

# Create and register Step Functions state machine
create_state_machine() {
    echo -e "${YELLOW}Creating Step Functions state machine...${NC}"
    
    # Replace Lambda ARNs with local endpoints
    cat statemachine/compass.asl.json | \
        sed 's|${ExtractRedtailFunctionArn}|arn:aws:lambda:us-east-1:123456789012:function:dev-extract-redtail-data|g' | \
        sed 's|${ExtractOrionFunctionArn}|arn:aws:lambda:us-east-1:123456789012:function:dev-extract-orion-data|g' | \
        sed 's|${ConsolidateDataFunctionArn}|arn:aws:lambda:us-east-1:123456789012:function:dev-consolidate-compass-data|g' | \
        sed 's|${CalculateRMDFunctionArn}|arn:aws:lambda:us-east-1:123456789012:function:dev-calculate-rmd|g' | \
        sed 's|${StoreDataFunctionArn}|arn:aws:lambda:us-east-1:123456789012:function:dev-store-compass-data|g' \
        > /tmp/local-statemachine.json
    
    # Create state machine in Step Functions Local
    STATE_MACHINE_ARN=$(aws stepfunctions create-state-machine \
        --endpoint-url http://localhost:$STEPFUNCTIONS_PORT \
        --name compass-extraction-local \
        --definition file:///tmp/local-statemachine.json \
        --role-arn "arn:aws:iam::123456789012:role/StepFunctionsRole" \
        --query 'stateMachineArn' \
        --output text 2>/dev/null || \
    aws stepfunctions describe-state-machine \
        --endpoint-url http://localhost:$STEPFUNCTIONS_PORT \
        --state-machine-arn arn:aws:states:us-east-1:123456789012:stateMachine:compass-extraction-local \
        --query 'stateMachineArn' \
        --output text)
    
    echo -e "${GREEN}✅ State machine created: $STATE_MACHINE_ARN${NC}"
}

# Test individual Lambda functions
test_lambda_functions() {
    echo -e "${BLUE}Testing Lambda functions individually...${NC}"
    
    # Test Redtail extraction
    echo -e "${YELLOW}Testing Redtail extraction...${NC}"
    sam local invoke ExtractRedtailFunction \
        --event events/test_redtail.json \
        --env-vars env.json \
        --docker-network compass-network
    
    # Test Orion extraction
    echo -e "${YELLOW}Testing Orion extraction (mock)...${NC}"
    sam local invoke ExtractOrionFunction \
        --event events/test_orion.json \
        --env-vars env.json \
        --docker-network compass-network
    
    echo -e "${GREEN}✅ Lambda function tests complete${NC}"
}

# Execute Step Functions locally
execute_step_functions() {
    echo -e "${BLUE}Executing Step Functions state machine...${NC}"
    
    EXECUTION_NAME="test-execution-$(date +%s)"
    
    EXECUTION_ARN=$(aws stepfunctions start-execution \
        --endpoint-url http://localhost:$STEPFUNCTIONS_PORT \
        --state-machine-arn arn:aws:states:us-east-1:123456789012:stateMachine:compass-extraction-local \
        --name "$EXECUTION_NAME" \
        --input '{
            "client_id": "17796",
            "client_email": "garry.peters@outlook.com",
            "orion_key": "GP-001",
            "skip_orion": true,
            "meeting_id": "test-meeting-001"
        }' \
        --query 'executionArn' \
        --output text)
    
    echo -e "${GREEN}✅ Execution started: $EXECUTION_ARN${NC}"
    
    # Wait and check status
    echo -e "${YELLOW}Waiting for execution to complete...${NC}"
    sleep 5
    
    # Get execution status
    STATUS=$(aws stepfunctions describe-execution \
        --endpoint-url http://localhost:$STEPFUNCTIONS_PORT \
        --execution-arn "$EXECUTION_ARN" \
        --query 'status' \
        --output text)
    
    echo -e "${BLUE}Execution status: $STATUS${NC}"
    
    # Get execution history
    echo -e "${YELLOW}Execution history:${NC}"
    aws stepfunctions get-execution-history \
        --endpoint-url http://localhost:$STEPFUNCTIONS_PORT \
        --execution-arn "$EXECUTION_ARN" \
        --query 'events[?type==`TaskStateExited`].[timestamp, stateExitedEventDetails.name]' \
        --output table
    
    # Get output if succeeded
    if [ "$STATUS" = "SUCCEEDED" ]; then
        echo -e "${GREEN}✅ Step Functions execution succeeded!${NC}"
        aws stepfunctions describe-execution \
            --endpoint-url http://localhost:$STEPFUNCTIONS_PORT \
            --execution-arn "$EXECUTION_ARN" \
            --query 'output' \
            --output text | jq '.'
    else
        echo -e "${RED}❌ Step Functions execution failed or is still running${NC}"
    fi
}

# Clean up
cleanup() {
    echo -e "${YELLOW}Cleaning up...${NC}"
    
    # Stop SAM Local
    if [ ! -z "$SAM_PID" ]; then
        kill $SAM_PID 2>/dev/null || true
    fi
    
    # Stop Docker services
    docker-compose -f docker-compose.local.yml down
    
    echo -e "${GREEN}✅ Cleanup complete${NC}"
}

# Main execution
main() {
    case "${1}" in
        "start")
            check_prerequisites
            start_local_services
            build_lambdas
            start_sam_local
            setup_local_secrets
            create_state_machine
            echo ""
            echo -e "${GREEN}🎉 Local testing environment ready!${NC}"
            echo ""
            echo "Services running:"
            echo "  - Step Functions Local: http://localhost:$STEPFUNCTIONS_PORT"
            echo "  - SAM Local Lambda: http://localhost:$LAMBDA_PORT"
            echo "  - LocalStack: http://localhost:$LOCALSTACK_PORT"
            echo ""
            echo "To test: ./test-local.sh execute"
            ;;
        
        "execute")
            execute_step_functions
            ;;
        
        "test-lambdas")
            test_lambda_functions
            ;;
        
        "stop")
            cleanup
            ;;
        
        "status")
            echo "Step Functions Local status:"
            curl -s http://localhost:$STEPFUNCTIONS_PORT || echo "Not running"
            echo ""
            echo "SAM Local status:"
            curl -s http://localhost:$LAMBDA_PORT || echo "Not running"
            echo ""
            echo "LocalStack status:"
            curl -s http://localhost:$LOCALSTACK_PORT/_localstack/health | jq '.' || echo "Not running"
            ;;
        
        *)
            check_prerequisites
            start_local_services
            build_lambdas
            start_sam_local
            setup_local_secrets
            create_state_machine
            sleep 2
            execute_step_functions
            ;;
    esac
}

# Trap cleanup on exit
trap cleanup EXIT

# Run main
main "$@"