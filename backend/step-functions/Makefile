# TAI-Evexia Step Functions Makefile
# Simplifies common development tasks

.PHONY: help build test deploy clean local

# Default target
help:
	@echo "TAI-Evexia Step Functions - Available Commands:"
	@echo ""
	@echo "  make build          - Build Lambda functions with SAM"
	@echo "  make test           - Test Lambda functions locally (simple)"
	@echo "  make test-full      - Test with Step Functions Local (Docker)"
	@echo "  make deploy         - Deploy to AWS"
	@echo "  make deploy-prod    - Deploy to production"
	@echo "  make clean          - Clean build artifacts"
	@echo "  make local          - Start local testing environment"
	@echo "  make stop           - Stop local services"
	@echo ""

# Install dependencies
install:
	@echo "Installing dependencies..."
	@command -v sam >/dev/null 2>&1 || brew install aws-sam-cli
	@command -v jq >/dev/null 2>&1 || brew install jq
	@command -v docker >/dev/null 2>&1 || echo "Please install Docker Desktop"
	@echo "Dependencies installed!"

# Build Lambda functions
build:
	@echo "Building Lambda functions..."
	@sam build --template-file template.yaml --parallel
	@echo "Build complete!"

# Simple Lambda testing (no Step Functions)
test: build
	@echo "Testing Lambda functions locally..."
	@./test-lambda-simple.sh

# Full testing with Step Functions Local
test-full: build
	@echo "Starting full local testing environment..."
	@./test-local.sh

# Start local environment
local:
	@echo "Starting local services..."
	@./test-local.sh start

# Stop local environment
stop:
	@echo "Stopping local services..."
	@./test-local.sh stop

# Deploy to AWS (development)
deploy: build
	@echo "Deploying to AWS (dev)..."
	@ENVIRONMENT=dev ./deploy.sh

# Deploy to AWS (production)
deploy-prod: build
	@echo "Deploying to AWS (production)..."
	@read -p "Are you sure you want to deploy to production? [y/N] " confirm && \
	[ "$$confirm" = "y" ] && ENVIRONMENT=prod ./deploy.sh || echo "Deployment cancelled"

# Clean build artifacts
clean:
	@echo "Cleaning build artifacts..."
	@rm -rf .aws-sam
	@rm -rf sam-local.log
	@rm -f /tmp/local-statemachine.json
	@rm -f /tmp/consolidation_event.json
	@docker-compose -f docker-compose.local.yml down 2>/dev/null || true
	@echo "Clean complete!"

# Quick test of individual functions
test-redtail:
	@echo '{"client_id": "17796"}' | \
		sam local invoke ExtractRedtailFunction --env-vars env-mock.json --event -

test-orion:
	@echo '{"orion_key": "GP-001", "skip_orion": true}' | \
		sam local invoke ExtractOrionFunction --env-vars env-mock.json --event -

test-consolidate:
	@sam local invoke ConsolidateDataFunction \
		--env-vars env-mock.json \
		--event events/test_consolidation.json

# Docker commands
docker-up:
	@docker-compose -f docker-compose.local.yml up -d

docker-down:
	@docker-compose -f docker-compose.local.yml down

docker-logs:
	@docker-compose -f docker-compose.local.yml logs -f

# AWS commands for deployed stack
aws-list-executions:
	@aws stepfunctions list-executions \
		--state-machine-arn $$(aws cloudformation describe-stacks \
			--stack-name tai-evexia-compass-dev \
			--query "Stacks[0].Outputs[?OutputKey=='StateMachineArn'].OutputValue" \
			--output text) \
		--max-items 5

aws-start-execution:
	@aws stepfunctions start-execution \
		--state-machine-arn $$(aws cloudformation describe-stacks \
			--stack-name tai-evexia-compass-dev \
			--query "Stacks[0].Outputs[?OutputKey=='StateMachineArn'].OutputValue" \
			--output text) \
		--input '{"client_id":"17796","skip_orion":true}'

# Development workflow
dev: build test
	@echo "Ready for development!"

# CI/CD workflow
ci: install build test
	@echo "CI checks passed!"