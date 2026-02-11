#!/bin/bash

# TAI-Evexia Step Functions Deployment Script
# This script deploys the Step Functions and Lambda functions using SAM

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
STACK_NAME=${STACK_NAME:-"tai-evexia-compass"}
ENVIRONMENT=${ENVIRONMENT:-"dev"}
AWS_REGION=${AWS_REGION:-"us-east-1"}
S3_BUCKET=${S3_BUCKET:-""}

echo -e "${GREEN}🚀 TAI-Evexia Step Functions Deployment${NC}"
echo "================================================"
echo "Stack Name: $STACK_NAME"
echo "Environment: $ENVIRONMENT"
echo "Region: $AWS_REGION"
echo ""

# Check prerequisites
check_prerequisites() {
    echo -e "${YELLOW}Checking prerequisites...${NC}"
    
    # Check if AWS CLI is installed
    if ! command -v aws &> /dev/null; then
        echo -e "${RED}❌ AWS CLI is not installed${NC}"
        echo "Please install AWS CLI: https://aws.amazon.com/cli/"
        exit 1
    fi
    
    # Check if SAM CLI is installed
    if ! command -v sam &> /dev/null; then
        echo -e "${RED}❌ SAM CLI is not installed${NC}"
        echo "Please install SAM CLI: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html"
        exit 1
    fi
    
    # Check AWS credentials
    if ! aws sts get-caller-identity &> /dev/null; then
        echo -e "${RED}❌ AWS credentials not configured${NC}"
        echo "Please run: aws configure"
        exit 1
    fi
    
    echo -e "${GREEN}✅ All prerequisites met${NC}"
}

# Create S3 bucket for SAM deployments if not specified
create_deployment_bucket() {
    if [ -z "$S3_BUCKET" ]; then
        ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
        S3_BUCKET="sam-deployments-${ACCOUNT_ID}-${AWS_REGION}"
        
        echo -e "${YELLOW}Creating S3 bucket for deployments: $S3_BUCKET${NC}"
        
        if aws s3 ls "s3://${S3_BUCKET}" 2>&1 | grep -q 'NoSuchBucket'; then
            aws s3 mb "s3://${S3_BUCKET}" --region "${AWS_REGION}"
            echo -e "${GREEN}✅ S3 bucket created${NC}"
        else
            echo -e "${GREEN}✅ S3 bucket already exists${NC}"
        fi
    fi
}

# Build the SAM application
build_application() {
    echo -e "${YELLOW}Building SAM application...${NC}"
    
    sam build \
        --template-file template.yaml \
        --parallel
    
    echo -e "${GREEN}✅ Build complete${NC}"
}

# Deploy the SAM application
deploy_application() {
    echo -e "${YELLOW}Deploying SAM application...${NC}"
    
    sam deploy \
        --template-file .aws-sam/build/template.yaml \
        --stack-name "${STACK_NAME}-${ENVIRONMENT}" \
        --s3-bucket "${S3_BUCKET}" \
        --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND \
        --parameter-overrides \
            Environment="${ENVIRONMENT}" \
        --region "${AWS_REGION}" \
        --no-confirm-changeset \
        --no-fail-on-empty-changeset
    
    echo -e "${GREEN}✅ Deployment complete${NC}"
}

# Get stack outputs
get_outputs() {
    echo -e "${YELLOW}Getting stack outputs...${NC}"
    
    aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}-${ENVIRONMENT}" \
        --query 'Stacks[0].Outputs' \
        --output table \
        --region "${AWS_REGION}"
    
    # Get API endpoint
    API_ENDPOINT=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}-${ENVIRONMENT}" \
        --query "Stacks[0].Outputs[?OutputKey=='ApiEndpoint'].OutputValue" \
        --output text \
        --region "${AWS_REGION}")
    
    STATE_MACHINE_ARN=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}-${ENVIRONMENT}" \
        --query "Stacks[0].Outputs[?OutputKey=='StateMachineArn'].OutputValue" \
        --output text \
        --region "${AWS_REGION}")
    
    echo ""
    echo -e "${GREEN}🎉 Deployment successful!${NC}"
    echo ""
    echo "API Endpoint: $API_ENDPOINT"
    echo "State Machine ARN: $STATE_MACHINE_ARN"
    echo ""
    echo "To test the deployment:"
    echo "  1. Execute Step Function:"
    echo "     aws stepfunctions start-execution \\"
    echo "       --state-machine-arn $STATE_MACHINE_ARN \\"
    echo "       --input '{\"client_id\":\"test-client\",\"skip_orion\":true}'"
    echo ""
    echo "  2. Check execution status:"
    echo "     aws stepfunctions list-executions \\"
    echo "       --state-machine-arn $STATE_MACHINE_ARN"
}

# Main deployment flow
main() {
    check_prerequisites
    create_deployment_bucket
    build_application
    deploy_application
    get_outputs
}

# Handle command line arguments
case "${1}" in
    "build")
        check_prerequisites
        build_application
        ;;
    "deploy")
        check_prerequisites
        create_deployment_bucket
        deploy_application
        get_outputs
        ;;
    "delete")
        echo -e "${YELLOW}Deleting stack ${STACK_NAME}-${ENVIRONMENT}...${NC}"
        aws cloudformation delete-stack --stack-name "${STACK_NAME}-${ENVIRONMENT}" --region "${AWS_REGION}"
        echo -e "${GREEN}✅ Stack deletion initiated${NC}"
        ;;
    "test")
        STATE_MACHINE_ARN=$(aws cloudformation describe-stacks \
            --stack-name "${STACK_NAME}-${ENVIRONMENT}" \
            --query "Stacks[0].Outputs[?OutputKey=='StateMachineArn'].OutputValue" \
            --output text \
            --region "${AWS_REGION}")
        
        echo -e "${YELLOW}Starting test execution...${NC}"
        EXECUTION_ARN=$(aws stepfunctions start-execution \
            --state-machine-arn "$STATE_MACHINE_ARN" \
            --input '{"client_id":"17796","client_email":"garry.peters@outlook.com","skip_orion":true}' \
            --query 'executionArn' \
            --output text)
        
        echo "Execution started: $EXECUTION_ARN"
        echo "Checking status..."
        
        sleep 5
        aws stepfunctions describe-execution \
            --execution-arn "$EXECUTION_ARN" \
            --query 'status' \
            --output text
        ;;
    *)
        main
        ;;
esac