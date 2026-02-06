"""
Lambda function to extract client data from Redtail CRM.
Ported from evexia-dagster/compass_etl/resources/redtail_client.py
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

# AWS clients
secrets_client = boto3.client('secretsmanager')

class RedtailExtractor:
    """Extract data from Redtail CRM API"""
    
    def __init__(self, credentials: Dict[str, str]):
        self.api_key = credentials['api_key']
        self.username = credentials['username']
        self.password = credentials['password']
        self.base_url = "https://crm.redtailtechnology.com/api/public/v1"
        self.user_key = None
        self.headers = {}
        
    def authenticate(self) -> str:
        """Get UserKey for authentication using Basic Auth"""
        credentials = f"{self.api_key}:{self.username}:{self.password}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        auth_url = f"{self.base_url}/authentication"
        headers = {
            "Authorization": f"Basic {encoded_credentials}",
            "Content-Type": "application/json",
        }
        
        try:
            response = requests.get(auth_url, headers=headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract UserKey from response - try multiple locations
            if "authenticated_user" in data:
                auth_user = data["authenticated_user"]
                self.user_key = auth_user.get("user_key") or auth_user.get("UserKey") or auth_user.get("userKey")
            
            if not self.user_key:
                self.user_key = data.get("UserKey") or data.get("user_key") or data.get("userkey")
            
            if not self.user_key:
                raise ValueError(f"No UserKey found in authentication response")
            
            # Set headers for subsequent requests using Userkeyauth format
            auth_string = f"{self.api_key}:{self.user_key}"
            encoded_auth = base64.b64encode(auth_string.encode()).decode()
            
            self.headers = {
                "Authorization": f"Userkeyauth {encoded_auth}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            
            logger.info(f"Successfully authenticated with Redtail (UserKey: {self.user_key[:20]}...)")
            return self.user_key
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Authentication failed: {str(e)}")
            raise
    
    def get_contact(self, contact_id: str) -> Dict[str, Any]:
        """Get contact details from Redtail"""
        url = f"{self.base_url}/contacts/{contact_id}"
        
        response = requests.get(url, headers=self.headers, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        # Handle nested structure from Redtail API
        if 'contact' in data:
            return data['contact']
        return data
    
    def get_contact_udfs(self, contact_id: str) -> Dict[str, Any]:
        """Get User Defined Fields for a contact"""
        url = f"{self.base_url}/contacts/{contact_id}/udf"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"No UDFs found for contact {contact_id}")
                return {}
            raise
    
    def get_contact_notes(self, contact_id: str) -> Dict[str, Any]:
        """Get notes for a contact"""
        url = f"{self.base_url}/contacts/{contact_id}/notes"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"No notes found for contact {contact_id}")
                return {"notes": []}
            raise
    
    def search_by_email(self, email: str) -> Optional[str]:
        """Search for contact by email and return Redtail ID"""
        url = f"{self.base_url}/contacts/search"
        params = {"email": email}
        
        response = requests.get(url, headers=self.headers, params=params, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        if data.get("contacts"):
            return data["contacts"][0]["id"]
        return None
    
    def extract_all_fields(self, contact_id: str) -> Dict[str, Any]:
        """Extract all 23 Redtail fields for Compass"""
        
        # Get main contact data
        contact = self.get_contact(contact_id)
        
        # Get UDFs
        udfs = self.get_contact_udfs(contact_id)
        
        # Get notes
        notes = self.get_contact_notes(contact_id)
        
        # Map to our 23 fields
        # Handle both individuals and trusts/companies
        client_name = contact.get('company_name') or contact.get('full_name') or f"{contact.get('first_name', '')} {contact.get('last_name', '')}".strip()
        
        mapped_data = {
            # Basic Information (8 fields)
            "client_name": client_name,
            "spouse_name": contact.get('spouse_name'),
            "client_dob": contact.get('date_of_birth') or contact.get('dob'),
            "spouse_dob": contact.get('spouse_dob'),
            "phone": self._get_phone(contact),
            "email": self._get_email(contact),
            "address": self._format_address(contact.get('addresses', [{}])[0] if contact.get('addresses') else {}),
            "client_since": contact.get('client_since'),
            
            # Important Information (7 fields)
            "emergency_contact": udfs.get('emergency_contact'),
            "trusted_contact": udfs.get('trusted_contact'),
            "poa_financial": udfs.get('poa_financial'),
            "poa_healthcare": udfs.get('poa_healthcare'),
            "beneficiaries": udfs.get('beneficiaries'),
            "estate_docs_location": udfs.get('estate_docs_location'),
            
            # Professional Team (3 fields)
            "cpa_name": self._get_professional(contact, 'cpa'),
            "attorney_name": self._get_professional(contact, 'attorney'),
            "insurance_agent": self._get_professional(contact, 'insurance'),
            
            # Servicing (2 fields)
            "last_review_date": contact.get('servicing', {}).get('last_review'),
            "next_review_date": contact.get('servicing', {}).get('next_review'),
            
            # Notes and Status (3 fields)
            "notes": self._get_latest_note(notes),
            "tags": [tag['name'] for tag in contact.get('tag_memberships', [])],
            "category": contact.get('category'),
            "status": contact.get('status') if isinstance(contact.get('status'), str) else contact.get('status', {}).get('name') if isinstance(contact.get('status'), dict) else None
        }
        
        return {
            "mapped_fields": mapped_data,
            "raw_data": {
                "contact": contact,
                "udfs": udfs,
                "notes": notes
            }
        }
    
    def _get_phone(self, contact: Dict) -> Optional[str]:
        """Extract primary phone number"""
        phones = contact.get('phones', [])
        if phones:
            return phones[0].get('number')
        # Fallback to phone field if exists
        return contact.get('phone')
    
    def _get_email(self, contact: Dict) -> Optional[str]:
        """Extract primary email"""
        emails = contact.get('emails', [])
        if emails:
            return emails[0].get('address')
        # Fallback to email field if exists
        return contact.get('email')
    
    def _format_address(self, address_obj: Dict) -> Optional[str]:
        """Format address object into string"""
        if not address_obj:
            return None
        parts = [
            address_obj.get('street'),
            address_obj.get('city'),
            address_obj.get('state'),
            address_obj.get('zip')
        ]
        return ', '.join(filter(None, parts))
    
    def _get_professional(self, contact: Dict, prof_type: str) -> Optional[str]:
        """Extract professional contact information"""
        professionals = contact.get('professionals', {})
        return professionals.get(prof_type)
    
    def _get_latest_note(self, notes_response: Dict) -> Optional[str]:
        """Get the most recent note text"""
        notes = notes_response.get('notes', [])
        if notes:
            return notes[0].get('text')
        return None


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Lambda handler for Redtail data extraction.
    
    Event structure:
    {
        "client_id": "redtail_contact_id",
        "client_email": "email@example.com"  # Optional, used if ID not provided
    }
    """
    logger.info(f"Starting Redtail extraction with event: {json.dumps(event)}")
    
    try:
        # Check if we should use mock data
        if os.environ.get('USE_MOCK_DATA', 'false').lower() == 'true':
            logger.info("Using mock data as requested")
            return get_mock_redtail_data(event, context)
        
        # Get credentials - first try environment variables, then Secrets Manager
        if os.environ.get('REDTAIL_API_KEY'):
            logger.info("Using credentials from environment variables")
            credentials = {
                'api_key': os.environ['REDTAIL_API_KEY'],
                'username': os.environ['REDTAIL_USERNAME'],
                'password': os.environ['REDTAIL_PASSWORD']
            }
        elif os.environ.get('REDTAIL_SECRET_ARN'):
            logger.info("Getting credentials from Secrets Manager")
            secret_arn = os.environ['REDTAIL_SECRET_ARN']
            secret_response = secrets_client.get_secret_value(SecretId=secret_arn)
            credentials = json.loads(secret_response['SecretString'])
        else:
            raise ValueError("No credentials available - set REDTAIL_API_KEY or REDTAIL_SECRET_ARN")
        
        # Initialize extractor
        extractor = RedtailExtractor(credentials)
        extractor.authenticate()
        
        # Get contact ID (from event or search by email)
        contact_id = event.get('client_id')
        
        if not contact_id and event.get('client_email'):
            logger.info(f"Searching for contact by email: {event['client_email']}")
            contact_id = extractor.search_by_email(event['client_email'])
            if not contact_id:
                raise ValueError(f"No contact found with email: {event['client_email']}")
        
        if not contact_id:
            raise ValueError("Either client_id or client_email must be provided")
        
        logger.info(f"Extracting data for contact ID: {contact_id}")
        
        # Extract all fields
        data = extractor.extract_all_fields(contact_id)
        
        # Return structured response
        return {
            "statusCode": 200,
            "source": "redtail",
            "contact_id": contact_id,
            "data": data['mapped_fields'],
            "raw_data": data['raw_data'],
            "extraction_timestamp": datetime.utcnow().isoformat(),
            "request_id": context.aws_request_id
        }
        
    except Exception as e:
        logger.error(f"Extraction failed: {str(e)}")
        return {
            "statusCode": 500,
            "source": "redtail",
            "error": str(e),
            "error_type": type(e).__name__,
            "request_id": context.aws_request_id if context else "local-test"
        }


def get_mock_redtail_data(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Return mock Redtail data for testing"""
    
    mock_data = {
        "client_name": "Garry Peters",
        "spouse_name": "Kathy Peters",
        "client_dob": "1953-08-27",
        "spouse_dob": "1957-04-02",
        "phone": "(555) 123-4567",
        "email": "garry.peters@outlook.com",
        "address": "123 Main Street, Anytown, CA, 90210",
        "client_since": "2015-03-15",
        "emergency_contact": "John Peters (Son) - (555) 987-6543",
        "trusted_contact": "Jane Peters (Daughter) - (555) 456-7890",
        "poa_financial": "John Peters",
        "poa_healthcare": "Kathy Peters",
        "beneficiaries": "Kathy Peters (50%), John Peters (25%), Jane Peters (25%)",
        "estate_docs_location": "Home safe and copy with attorney",
        "cpa_name": "Smith & Associates CPA",
        "attorney_name": "Johnson Law Firm",
        "insurance_agent": "State Farm - Bob Wilson",
        "last_review_date": "2024-10-15",
        "next_review_date": "2025-04-15",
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
        "mock_data": True,
        "extraction_timestamp": datetime.utcnow().isoformat(),
        "request_id": context.aws_request_id if context else "local-test"
    }