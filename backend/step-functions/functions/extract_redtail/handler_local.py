"""
Lambda function to extract client data from Redtail CRM.
Local testing version with LocalStack support.
"""
import json
import base64
import boto3
import requests
from datetime import datetime
from typing import Dict, Any, Optional
import os
import logging

# Setup logging
logger = logging.getLogger()
logger.setLevel(os.environ.get('LOG_LEVEL', 'INFO'))

# AWS clients - with LocalStack endpoint support
endpoint_url = os.environ.get('AWS_ENDPOINT_URL')
if endpoint_url:
    logger.info(f"Using LocalStack endpoint: {endpoint_url}")
    secrets_client = boto3.client('secretsmanager', endpoint_url=endpoint_url, 
                                  region_name='us-east-1',
                                  aws_access_key_id='test',
                                  aws_secret_access_key='test')
else:
    secrets_client = boto3.client('secretsmanager')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Lambda handler for Redtail data extraction.
    Supports both real API calls and mock data for local testing.
    """
    logger.info(f"Starting Redtail extraction with event: {json.dumps(event)}")
    
    try:
        # Check if we should use mock data for local testing
        if os.environ.get('USE_MOCK_DATA', 'false').lower() == 'true':
            logger.info("Using mock Redtail data for local testing")
            return get_mock_redtail_data(event)
        
        # For local testing without real Redtail API
        if endpoint_url:
            logger.info("LocalStack detected, returning mock data")
            return get_mock_redtail_data(event)
        
        # Real Redtail extraction would go here
        # For now, return mock data to test the flow
        return get_mock_redtail_data(event)
        
    except Exception as e:
        logger.error(f"Extraction failed: {str(e)}")
        return {
            "statusCode": 500,
            "source": "redtail",
            "error": str(e),
            "error_type": type(e).__name__,
            "request_id": context.aws_request_id if context else "local-test"
        }

def get_mock_redtail_data(event: Dict[str, Any]) -> Dict[str, Any]:
    """Return mock Redtail data for Garry Peters"""
    
    # Mock data based on Garry Peters from evexia-dagster
    mock_data = {
        # Basic Information
        "client_name": "Garry Peters",
        "spouse_name": "Kathy Peters",
        "client_dob": "1953-08-27",
        "spouse_dob": "1957-04-02",
        "phone": "(555) 123-4567",
        "email": "garry.peters@outlook.com",
        "address": "123 Main Street, Anytown, CA, 90210",
        "client_since": "2015-03-15",
        
        # Important Information
        "emergency_contact": "John Peters (Son) - (555) 987-6543",
        "trusted_contact": "Jane Peters (Daughter) - (555) 456-7890",
        "poa_financial": "John Peters",
        "poa_healthcare": "Kathy Peters",
        "beneficiaries": "Kathy Peters (50%), John Peters (25%), Jane Peters (25%)",
        "estate_docs_location": "Home safe and copy with attorney",
        
        # Professional Team
        "cpa_name": "Smith & Associates CPA",
        "attorney_name": "Johnson Law Firm",
        "insurance_agent": "State Farm - Bob Wilson",
        
        # Servicing
        "last_review_date": "2024-10-15",
        "next_review_date": "2025-04-15",
        
        # Notes and Status
        "notes": "Client prefers quarterly meetings. Focus on tax-efficient income strategies.",
        "tags": ["VIP", "Quarterly Review", "Tax Sensitive"],
        "category": "Retirement",
        "status": "Active"
    }
    
    return {
        "statusCode": 200,
        "source": "redtail",
        "contact_id": event.get('client_id', '17796'),
        "data": mock_data,
        "raw_data": {
            "contact": {"mock": True},
            "udfs": {"mock": True},
            "notes": {"mock": True}
        },
        "extraction_timestamp": datetime.utcnow().isoformat(),
        "request_id": "local-test-" + datetime.utcnow().strftime("%Y%m%d%H%M%S"),
        "mock_data": True
    }