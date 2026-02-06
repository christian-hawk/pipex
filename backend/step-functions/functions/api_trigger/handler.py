"""
Lambda function to trigger Step Functions from API Gateway.
"""
import json
import boto3
from datetime import datetime
from typing import Dict, Any
import logging
import os
import uuid

# Setup logging
logger = logging.getLogger()
logger.setLevel(os.environ.get('LOG_LEVEL', 'INFO'))

# AWS clients
sfn_client = boto3.client('stepfunctions')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Handle API Gateway request and trigger Step Functions.
    """
    logger.info(f"API trigger received: {event.get('httpMethod')} {event.get('path')}")
    
    try:
        # Get State Machine ARN from environment
        state_machine_arn = os.environ.get('STATE_MACHINE_ARN')
        if not state_machine_arn:
            raise ValueError("STATE_MACHINE_ARN not configured")
        
        # Handle different API paths
        path = event.get('path', '')
        method = event.get('httpMethod', '')
        
        if method == 'POST' and '/create' in path:
            # Parse request body
            body = json.loads(event.get('body', '{}'))
            
            # Validate required fields
            if not body.get('client_email') and not body.get('client_id'):
                return {
                    "statusCode": 400,
                    "body": json.dumps({
                        "error": "Either client_email or client_id is required"
                    }),
                    "headers": {
                        "Content-Type": "application/json",
                        "Access-Control-Allow-Origin": "*"
                    }
                }
            
            # Generate execution name
            execution_name = f"compass-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
            
            # Prepare Step Functions input
            sfn_input = {
                "client_email": body.get('client_email'),
                "client_id": body.get('client_id'),
                "orion_key": body.get('orion_key', body.get('client_id')),
                "meeting_id": body.get('meeting_id', execution_name),
                "trigger_type": body.get('trigger_type', 'api'),
                "skip_orion": body.get('skip_orion', False),
                "store_data": body.get('store_data', False)
            }
            
            # Start Step Functions execution
            response = sfn_client.start_execution(
                stateMachineArn=state_machine_arn,
                name=execution_name,
                input=json.dumps(sfn_input)
            )
            
            logger.info(f"Started execution: {response['executionArn']}")
            
            return {
                "statusCode": 202,
                "body": json.dumps({
                    "message": "Compass extraction started",
                    "execution_name": execution_name,
                    "execution_arn": response['executionArn'],
                    "started_at": response['startDate'].isoformat()
                }),
                "headers": {
                    "Content-Type": "application/json",
                    "Access-Control-Allow-Origin": "*"
                }
            }
            
        elif method == 'GET' and '/status' in path:
            # Get execution status
            path_params = event.get('pathParameters', {})
            compass_id = path_params.get('compass_id')
            
            if not compass_id:
                return {
                    "statusCode": 400,
                    "body": json.dumps({"error": "compass_id is required"}),
                    "headers": {
                        "Content-Type": "application/json",
                        "Access-Control-Allow-Origin": "*"
                    }
                }
            
            # Build execution ARN
            execution_arn = f"{state_machine_arn.replace(':stateMachine:', ':execution:')}:{compass_id}"
            
            try:
                # Get execution details
                execution = sfn_client.describe_execution(executionArn=execution_arn)
                
                # Get execution history if completed
                output = None
                if execution['status'] == 'SUCCEEDED':
                    output = json.loads(execution.get('output', '{}'))
                
                return {
                    "statusCode": 200,
                    "body": json.dumps({
                        "execution_name": compass_id,
                        "status": execution['status'],
                        "started_at": execution['startDate'].isoformat(),
                        "stopped_at": execution.get('stopDate', datetime.utcnow()).isoformat() if execution['status'] != 'RUNNING' else None,
                        "output": output
                    }),
                    "headers": {
                        "Content-Type": "application/json",
                        "Access-Control-Allow-Origin": "*"
                    }
                }
            except sfn_client.exceptions.ExecutionDoesNotExist:
                return {
                    "statusCode": 404,
                    "body": json.dumps({"error": "Execution not found"}),
                    "headers": {
                        "Content-Type": "application/json",
                        "Access-Control-Allow-Origin": "*"
                    }
                }
        
        else:
            return {
                "statusCode": 405,
                "body": json.dumps({"error": "Method not allowed"}),
                "headers": {
                    "Content-Type": "application/json",
                    "Access-Control-Allow-Origin": "*"
                }
            }
            
    except Exception as e:
        logger.error(f"API trigger failed: {str(e)}")
        return {
            "statusCode": 500,
            "body": json.dumps({
                "error": str(e),
                "error_type": type(e).__name__
            }),
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            }
        }
