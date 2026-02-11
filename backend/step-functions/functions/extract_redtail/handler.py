"""
Lambda function to extract client data from Redtail CRM.
Ported from evexia-dagster/compass_etl/resources/redtail_client.py
"""
import json
import base64
import requests
from datetime import datetime
from typing import Dict, Any, Optional, List
import os
import logging

# Setup logging
logger = logging.getLogger()
logger.setLevel(os.environ.get('LOG_LEVEL', 'INFO'))

# Lazy-loaded AWS clients
_secrets_client: Optional[Any] = None

def get_secrets_client():
    """Lazy load Secrets Manager client only when needed."""
    global _secrets_client
    if _secrets_client is None:
        try:
            import boto3
            _secrets_client = boto3.client('secretsmanager')
        except Exception as e:
            logger.warning(f"AWS Secrets Manager not available: {e}")
            return None
    return _secrets_client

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
        """Get contact details from Redtail with addresses, phones, and emails"""
        # Get main contact data
        url = f"{self.base_url}/contacts/{contact_id}"
        response = requests.get(url, headers=self.headers, timeout=30)
        response.raise_for_status()

        data = response.json()
        contact = data['contact'] if 'contact' in data else data

        # Fetch addresses, phones, and emails from separate endpoints
        try:
            addresses_response = requests.get(f"{self.base_url}/contacts/{contact_id}/addresses", headers=self.headers, timeout=30)
            if addresses_response.status_code == 200:
                contact['addresses'] = addresses_response.json().get('addresses', [])
        except Exception as e:
            logger.warning(f"Could not fetch addresses: {e}")
            contact['addresses'] = []

        try:
            phones_response = requests.get(f"{self.base_url}/contacts/{contact_id}/phones", headers=self.headers, timeout=30)
            if phones_response.status_code == 200:
                contact['phones'] = phones_response.json().get('phones', [])
        except Exception as e:
            logger.warning(f"Could not fetch phones: {e}")
            contact['phones'] = []

        try:
            emails_response = requests.get(f"{self.base_url}/contacts/{contact_id}/emails", headers=self.headers, timeout=30)
            if emails_response.status_code == 200:
                contact['emails'] = emails_response.json().get('emails', [])
        except Exception as e:
            logger.warning(f"Could not fetch emails: {e}")
            contact['emails'] = []

        return contact
    
    def get_contact_udfs(self, contact_id: str) -> Dict[str, Any]:
        """Get User Defined Fields for a contact"""
        url = f"{self.base_url}/contacts/{contact_id}/udfs"  # Changed to plural

        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            data = response.json()

            # Convert array of UDF objects to a simple dict for easier access
            udf_dict = {}
            for udf in data.get('contact_udfs', []):
                field_name = udf.get('contact_udf_field_name')
                field_value = udf.get('field_value')
                if field_name and field_value:
                    udf_dict[field_name] = field_value

            return udf_dict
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

    def get_professional_contacts(self, contact_id: str) -> List[Dict[str, Any]]:
        """Get professional contacts (CPA, attorney, etc.) for a contact"""
        url = f"{self.base_url}/contacts/{contact_id}/professional_contacts"

        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data.get('professional_contacts', [])
        except Exception as e:
            logger.warning(f"Could not fetch professional contacts: {e}")
            return []

    def get_written_agreements(self, contact_id: str) -> Dict[str, Any]:
        """Get written agreement review dates for a contact"""
        url = f"{self.base_url}/contacts/{contact_id}/war"

        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data.get('war', {})
        except Exception as e:
            logger.warning(f"Could not fetch written agreements: {e}")
            return {}

    def get_family_members(self, contact_id: str) -> List[Dict[str, Any]]:
        """Get family relationships for a contact"""
        url = f"{self.base_url}/contacts/{contact_id}/family"

        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data.get('contact_family', {}).get('members', [])
        except Exception as e:
            logger.warning(f"Could not fetch family members: {e}")
            return []

    def get_recent_notes(self, contact_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get recent notes for a contact"""
        url = f"{self.base_url}/contacts/{contact_id}/notes"
        params = {"per_page": limit}

        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            notes = data.get('notes', [])
            # Return simplified note data
            return [{
                "id": note.get("id"),
                "category": note.get("category"),
                "type": note.get("note_type_description"),
                "body": note.get("body"),
                "createdAt": note.get("created_at")
            } for note in notes[:limit]]
        except Exception as e:
            logger.warning(f"Could not fetch notes: {e}")
            return []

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

        # DEBUG: Log contact structure to see what fields are available
        logger.info(f"Contact {contact_id} data structure: addresses={len(contact.get('addresses', []))}, phones={len(contact.get('phones', []))}, emails={len(contact.get('emails', []))}")
        if contact.get('addresses'):
            logger.info(f"First address: {contact['addresses'][0]}")

        # Get UDFs
        udfs = self.get_contact_udfs(contact_id)

        # Get notes
        notes = self.get_contact_notes(contact_id)

        # Get professional contacts
        professional_contacts = self.get_professional_contacts(contact_id)

        # Get written agreements
        written_agreements = self.get_written_agreements(contact_id)

        # Phase 3: Get family relationships
        family_members = self.get_family_members(contact_id)

        # Phase 4: Get recent notes
        recent_notes = self.get_recent_notes(contact_id, limit=5)

        # Map to our fields (expanded from 23 to 30+)
        # Handle both individuals and trusts/companies
        client_name = contact.get('company_name') or contact.get('full_name') or f"{contact.get('first_name', '')} {contact.get('last_name', '')}".strip()

        mapped_data = {
            # Basic Information (14 fields - expanded from 8)
            "client_name": client_name,
            "spouse_name": contact.get('spouse_name'),
            "client_dob": contact.get('date_of_birth') or contact.get('dob'),
            "spouse_dob": contact.get('spouse_dob'),
            "phone": self._get_phone(contact),
            "email": self._get_email(contact),
            "address": self._format_address(contact.get('addresses', [{}])[0] if contact.get('addresses') else {}),
            "client_since": contact.get('client_since'),

            # PHASE 1 ADDITIONS - From main contact (no extra API calls)
            "referral_source": contact.get('source'),  # Key fix! Maps to "source" field
            "marital_status": contact.get('marital_status'),
            "gender": contact.get('gender'),
            "referred_by": contact.get('referred_by'),
            "servicing_advisor": contact.get('servicing_advisor'),
            "writing_advisor": contact.get('writing_advisor'),
            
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
            "status": contact.get('status') if isinstance(contact.get('status'), str) else contact.get('status', {}).get('name') if isinstance(contact.get('status'), dict) else None,

            # Phase 3: Family relationships
            "family_members": family_members,
            "spouse_from_family": self._get_spouse_from_family(family_members),

            # Phase 4: Recent notes for meeting context
            "recent_notes": recent_notes
        }

        return {
            "mapped_fields": mapped_data,
            "raw_data": {
                "contact": contact,
                "udfs": udfs,
                "notes": notes,
                "professional_contacts": professional_contacts,
                "written_agreements": written_agreements,
                "family_members": family_members,
                "recent_notes": recent_notes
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
    
    def _format_address(self, address_obj: Dict) -> Optional[Dict[str, str]]:
        """Format address object into structured dict for database storage"""
        if not address_obj:
            return None

        # Return structured dictionary for proper database storage
        # Redtail API uses 'street_address', 'secondary_address', 'city', 'state', 'zip'
        address_dict = {
            'street': address_obj.get('street_address') or address_obj.get('street') or address_obj.get('address'),
            'city': address_obj.get('city'),
            'state': address_obj.get('state'),
            'zip': address_obj.get('zip')
        }

        # Only return if at least one field has data
        if any(address_dict.values()):
            return address_dict
        return None
    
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

    def _get_spouse_from_family(self, family_members: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Extract spouse information from family members list"""
        if not family_members:
            return None

        for member in family_members:
            relationship = member.get('relationship_name', '').lower()
            if relationship == 'spouse':
                return {
                    'contact_id': member.get('contact_id'),
                    'full_name': member.get('full_name'),
                    'first_name': member.get('first_name'),
                    'last_name': member.get('last_name')
                }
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
            client = get_secrets_client()
            if client is None:
                raise RuntimeError("AWS Secrets Manager not available. Use REDTAIL_API_KEY env vars instead.")
            secret_response = client.get_secret_value(SecretId=secret_arn)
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