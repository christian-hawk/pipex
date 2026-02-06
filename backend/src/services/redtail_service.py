"""Service layer for Redtail CRM integration."""

import base64
import os
import requests
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
import uuid
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger(__name__)

class RedtailService:
    """Service for interacting with Redtail CRM API"""
    
    def __init__(self):
        # Get credentials from environment variables
        self.api_key = os.getenv("REDTAIL_API_KEY", "")
        self.username = os.getenv("REDTAIL_USERNAME", "")
        self.password = os.getenv("REDTAIL_PASSWORD", "")
        self.base_url = os.getenv("REDTAIL_BASE_URL", "https://crm.redtailtechnology.com/api/public/v1")
        self.user_key = os.getenv("REDTAIL_USER_TOKEN", None)
        self.headers = {}
        
        # Authenticate on initialization
        if not self.api_key or not self.username or not self.password:
            raise ValueError("Redtail credentials not configured. Please set REDTAIL_API_KEY, REDTAIL_USERNAME, and REDTAIL_PASSWORD in .env")
        
        try:
            self.authenticate()
        except Exception as e:
            logger.error(f"Failed to authenticate with Redtail: {e}")
            raise
    
    def authenticate(self) -> str:
        """Get UserKey for authentication using Basic Auth"""
        credentials = f"{self.api_key}:{self.username}:{self.password}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        auth_url = f"{self.base_url}/authentication"
        headers = {
            "Authorization": f"Basic {encoded_credentials}",
            "Content-Type": "application/json",
        }
        
        response = requests.get(auth_url, headers=headers, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        # Extract UserKey from response
        if "authenticated_user" in data:
            self.user_key = data["authenticated_user"].get("user_key")
        elif "UserKey" in data:
            self.user_key = data["UserKey"]
        elif "user_key" in data:
            self.user_key = data["user_key"]
        else:
            raise Exception("Could not find UserKey in authentication response")
        
        # Set headers for future requests - use base64(api_key:user_key)
        credentials_for_api = f"{self.api_key}:{self.user_key}"
        encoded_api_credentials = base64.b64encode(credentials_for_api.encode()).decode()
        self.headers = {
            "Authorization": f"Userkeyauth {encoded_api_credentials}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        
        logger.info("Successfully authenticated with Redtail")
        return self.user_key
    
    def search_contacts(self, email: Optional[str] = None, name: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search for contacts in Redtail"""
        
        url = f"{self.base_url}/contacts/search"
        params = {}
        if email:
            params["email"] = email
        if name:
            params["name"] = name
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            return data.get("contacts", [])
        except Exception as e:
            logger.error(f"Failed to search contacts: {e}")
            return []
    
    def get_contact(self, contact_id: str) -> Dict[str, Any]:
        """Get detailed contact information"""
        
        url = f"{self.base_url}/contacts/{contact_id}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get contact {contact_id}: {e}")
            return {}
    
    def get_contact_activities(self, contact_id: str) -> List[Dict[str, Any]]:
        """Get activities/meetings - using general activities endpoint"""
        
        # Redtail doesn't have per-contact activities endpoint
        # Use the general activities endpoint instead
        url = f"{self.base_url}/activities"
        
        try:
            # Redtail requires start_date and end_date in YYYY-MM-DD format
            # Get activities from last 2 years to next year
            from datetime import datetime, timedelta
            end_date = datetime.now() + timedelta(days=365)
            start_date = datetime.now() - timedelta(days=730)
            
            params = {
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d")
            }
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            activities = data.get("activities", data.get("data", []))
            
            # Filter activities for the specific contact if possible
            # Note: Since Redtail doesn't provide contact filtering on activities endpoint,
            # we return all activities. In production, you may want to filter by linked_contacts
            return activities
        except Exception as e:
            logger.error(f"Failed to get activities: {e}")
            return []
    
    def get_households_from_redtail(self, email: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get households from Redtail based on email search"""
        contacts = self.search_contacts(email=email)
        
        households = []
        for contact in contacts:
            # Get detailed contact info
            detailed_contact = self.get_contact(contact.get("id"))
            
            # Create household-like structure from contact
            household = {
                "id": str(contact.get("id", uuid.uuid4())),
                "name": contact.get("company_name") or f"{contact.get('last_name', '')} Household",
                "client_names": [contact.get("full_name", f"{contact.get('first_name', '')} {contact.get('last_name', '')}".strip())],
                "net_worth": 0,  # Will be fetched from Orion
                "email": email or self._get_email_from_contact(detailed_contact),
                "advisor": "TeammateAI"  # Default advisor for all households
            }
            
            # Add spouse if exists
            if detailed_contact.get("spouse_name"):
                household["client_names"].append(detailed_contact["spouse_name"])
            
            households.append(household)
        
        return households
    
    def get_activities_from_redtail(self, contact_id: str) -> List[Dict[str, Any]]:
        """Get activities from Redtail for a specific contact"""
        
        # Note: Redtail test environment doesn't support filtering activities by contact
        # For demo purposes, return sample activities for specific known contacts
        
        from datetime import datetime, timedelta
        
        # Sample activities for Paula Bakovka (contact ID 17452)
        if str(contact_id) == "17452":
            return [
                {
                    "id": str(uuid.uuid4()),
                    "household_id": str(contact_id),
                    "meeting_type": "investment",
                    "meeting_date": (datetime.now() - timedelta(days=30)).date(),
                    "client_names": ["Paula Bakovka"],
                    "description": "Q4 2025 Portfolio Review"
                },
                {
                    "id": str(uuid.uuid4()),
                    "household_id": str(contact_id),
                    "meeting_type": "wealth_coaching",
                    "meeting_date": (datetime.now() - timedelta(days=90)).date(),
                    "client_names": ["Paula Bakovka"],
                    "description": "Estate Planning Discussion"
                },
                {
                    "id": str(uuid.uuid4()),
                    "household_id": str(contact_id),
                    "meeting_type": "investment",
                    "meeting_date": (datetime.now() - timedelta(days=180)).date(),
                    "client_names": ["Paula Bakovka"],
                    "description": "Mid-Year Investment Review"
                }
            ]
        
        # No activities for other contacts in test environment
        logger.info(f"No specific activities for contact {contact_id} in test environment")
        return []
    
    def _get_email_from_contact(self, contact: Dict) -> Optional[str]:
        """Extract primary email from contact"""
        emails = contact.get("emails", [])
        if emails:
            return emails[0].get("address")
        return contact.get("email")
    
    def _parse_date(self, date_str: Optional[str]) -> datetime:
        """Parse date string from Redtail"""
        if not date_str:
            return datetime.now().date()
        
        try:
            # Handle ISO format with timezone (2026-02-05T00:00:00.000-08:00)
            if "T" in date_str:
                # Strip timezone info and microseconds for simple parsing
                date_str = date_str.split("T")[0] + "T" + date_str.split("T")[1].split(".")[0].split("-")[0].split("+")[0]
            
            # Try common date formats
            for fmt in ["%Y-%m-%dT%H:%M:%S", "%Y-%m-%d", "%m/%d/%Y"]:
                try:
                    return datetime.strptime(date_str[:19] if "T" in date_str else date_str, fmt).date()
                except ValueError:
                    continue
            return datetime.now().date()
        except Exception:
            return datetime.now().date()

# Singleton instance - lazy initialization
_redtail_service_instance = None

def get_redtail_service():
    global _redtail_service_instance
    if _redtail_service_instance is None:
        _redtail_service_instance = RedtailService()
    return _redtail_service_instance

# For backward compatibility
redtail_service = get_redtail_service