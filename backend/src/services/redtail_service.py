"""Service for interacting with Redtail CRM API"""

import os
import base64
import logging
import requests
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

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
        }
        
        logger.info(f"Successfully authenticated with Redtail (UserKey: {self.user_key[:10]}...)")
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
            data = response.json()

            # The response has a nested 'contact' object
            if "contact" in data:
                return data["contact"]
            return data
        except Exception as e:
            logger.error(f"Failed to get contact {contact_id}: {e}")
            return {}

    def get_contact_udfs(self, contact_id: str) -> List[Dict[str, Any]]:
        """
        Get user-defined fields for a contact.

        Important for fields like:
        - Tax Sensitive Client
        - Accounting Client
        - Permission to Share with EA
        - Orion Key (linking to Orion portfolio system)
        """
        url = f"{self.base_url}/contacts/{contact_id}/udfs"
        logger.info(f"Fetching UDFs from Redtail for contact {contact_id}")

        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            logger.debug(f"Redtail UDF response: {data}")

            # Extract UDFs from response
            if "contact_udfs" in data:
                logger.info(f"Found {len(data['contact_udfs'])} UDFs in 'contact_udfs' key")
                return data["contact_udfs"]
            elif "udfs" in data:
                logger.info(f"Found {len(data['udfs'])} UDFs in 'udfs' key")
                return data["udfs"]
            elif isinstance(data, list):
                logger.info(f"Found {len(data)} UDFs in response")
                return data
            else:
                logger.warning(f"Unexpected UDF response format: {list(data.keys())}")
                return []
        except Exception as e:
            logger.error(f"Failed to get UDFs for contact {contact_id}: {e}", exc_info=True)
            return []

    def get_orion_key_from_contact(self, contact_id: str, udf_field_name: str = "Orion Key") -> Optional[str]:
        """
        Extract the Orion client key from a contact's UDFs.

        Args:
            contact_id: The Redtail contact ID
            udf_field_name: The name of the UDF containing the Orion key (default: "Orion Key")

        Returns:
            The Orion client key if found, None otherwise
        """
        udfs = self.get_contact_udfs(contact_id)
        logger.info(f"Retrieved {len(udfs)} UDF fields for contact {contact_id}, looking for '{udf_field_name}'")

        for udf in udfs:
            # Check for the field name (might be in different keys depending on API version)
            field_name = udf.get("contact_udf_field_name") or udf.get("field_name") or udf.get("name")
            logger.debug(f"Checking UDF field: {field_name}")
            if field_name == udf_field_name:
                field_value = udf.get("field_value") or udf.get("value")
                logger.info(f"Found '{udf_field_name}' = '{field_value}' for contact {contact_id}")
                return field_value

        logger.warning(f"UDF field '{udf_field_name}' not found for contact {contact_id}")
        return None

    def get_activity(self, activity_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific activity by ID from Redtail."""
        url = f"{self.base_url}/activities/{activity_id}"

        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            data = response.json()

            # Redtail may return the activity directly or in an "activity" key
            if isinstance(data, dict):
                return data.get("activity", data)
            return data
        except Exception as e:
            logger.error(f"Failed to get activity {activity_id}: {e}")
            return None

    def get_contact_activities(self, contact_id: str) -> List[Dict[str, Any]]:
        """Get activities/meetings from Redtail API"""
        
        url = f"{self.base_url}/activities"
        
        try:
            # Get activities from last 30 days to next 30 days (more reasonable range)
            end_date = datetime.now() + timedelta(days=30)
            start_date = datetime.now() - timedelta(days=30)
            
            # Redtail prefers MM/DD/YYYY format
            params = {
                "start_date": start_date.strftime("%m/%d/%Y"),
                "end_date": end_date.strftime("%m/%d/%Y")
            }
            
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            activities = data.get("activities", [])
            
            logger.info(f"Retrieved {len(activities)} activities from Redtail API")
            
            # Note: Redtail activities don't have contact_id filtering in this endpoint
            # In production, you might need to use a different endpoint or filter client-side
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
            
            # Use both the search result and detailed contact for complete data
            first_name = detailed_contact.get("first_name") or contact.get("first_name", "")
            last_name = detailed_contact.get("last_name") or contact.get("last_name", "")
            full_name = detailed_contact.get("full_name") or contact.get("full_name") or f"{first_name} {last_name}".strip()
            company_name = detailed_contact.get("company_name") or contact.get("company_name")
            
            # Extract contact details
            phone = self._get_phone_from_contact(detailed_contact)
            address_data = self._get_address_from_contact(detailed_contact)

            # Create household-like structure from contact
            household = {
                "id": str(contact.get("id", uuid.uuid4())),
                "name": company_name or f"{last_name} Household" if last_name else full_name,
                "client_names": [full_name] if full_name else [],
                "net_worth": 0,  # Will be fetched from Orion
                "email": email or self._get_email_from_contact(detailed_contact),
                "phone": phone,
                "address": address_data,
                "advisor": detailed_contact.get("writing_advisor") or contact.get("writing_advisor") or "TeammateAI",
                "first_name": first_name,
                "last_name": last_name,
                "date_of_birth": detailed_contact.get("dob") or contact.get("dob"),
                "tax_id": detailed_contact.get("tax_id") or contact.get("tax_id"),
                "status": detailed_contact.get("status") or contact.get("status")
            }
            
            # Add spouse if exists
            spouse_name = detailed_contact.get("spouse_name") or contact.get("spouse_name")
            if spouse_name:
                household["client_names"].append(spouse_name)
            
            households.append(household)
        
        return households
    
    def get_activities_from_redtail(self, contact_id: str) -> List[Dict[str, Any]]:
        """Get activities from Redtail for a specific contact"""
        
        url = f"{self.base_url}/activities"
        
        try:
            # Get activities from last 30 days to next 60 days
            end_date = datetime.now() + timedelta(days=60)
            start_date = datetime.now() - timedelta(days=30)
            
            # Fetch ALL activities and filter by linked_contacts
            # Note: The contact_id parameter doesn't work as activities use linked_contacts instead
            params = {
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d")
            }
            
            # Add include header for more data
            headers_with_include = dict(self.headers)
            headers_with_include["include"] = "attendees,linked_contacts,activity_associations"
            
            logger.info(f"Fetching activities from Redtail for contact {contact_id}, date range {params['start_date']} to {params['end_date']}")
            response = requests.get(url, headers=headers_with_include, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            all_activities = data.get("activities", [])
            
            # Filter activities by linked_contacts
            contact_activities = []
            for activity in all_activities:
                linked_contacts = activity.get("linked_contacts", [])
                # Check if this contact_id is in the linked_contacts
                for linked_contact in linked_contacts:
                    if str(linked_contact.get("contact_id")) == str(contact_id):
                        contact_activities.append(activity)
                        break
            
            # Only return activities that are linked to this contact
            activities = contact_activities
            logger.info(f"Found {len(activities)} activities linked to contact {contact_id} out of {len(all_activities)} total activities")
            
            # Get contact info to get the name
            contact_name = "Client"
            try:
                contact = self.get_contact(contact_id)
                if contact:
                    contact_name = contact.get("full_name", f"{contact.get('first_name', '')} {contact.get('last_name', '')}".strip())
            except:
                pass
            
            # Transform Redtail activities to our format
            formatted_activities = []
            for activity in activities:
                # Parse the activity date
                activity_date_str = activity.get("start_date", "")
                if activity_date_str:
                    try:
                        # Handle ISO format with timezone
                        activity_date = datetime.fromisoformat(activity_date_str.replace('Z', '+00:00')).date()
                    except:
                        try:
                            # Try other formats
                            activity_date = datetime.strptime(activity_date_str.split("T")[0], "%Y-%m-%d").date()
                        except:
                            activity_date = datetime.now().date()
                else:
                    activity_date = datetime.now().date()
                
                # Determine meeting type based on activity details
                subject = (activity.get("subject") or "").lower()
                description = (activity.get("description") or "").lower()
                
                # Map to valid enum values: "investment" or "wealth_coaching"
                if any(word in subject + description for word in ["investment", "portfolio", "review", "performance"]):
                    meeting_type = "investment"
                else:
                    meeting_type = "wealth_coaching"
                
                # Use contact name if available, otherwise use subject
                if contact_name and contact_name != "Client":
                    client_names = [contact_name]
                else:
                    # Use the subject as the display name
                    client_names = [activity.get("subject", "Meeting")]
                
                formatted_activity = {
                    "id": str(activity.get("id", uuid.uuid4())),
                    "household_id": str(contact_id),
                    "meeting_type": meeting_type,
                    "meeting_date": activity_date,
                    "client_names": client_names,
                    "description": activity.get("subject") or activity.get("description") or "Meeting"
                }
                formatted_activities.append(formatted_activity)
            
            # Sort by date (newest first)
            formatted_activities.sort(key=lambda x: x["meeting_date"], reverse=True)
            
            logger.info(f"Returning {len(formatted_activities)} formatted activities for contact {contact_id}")
            return formatted_activities
            
        except Exception as e:
            logger.error(f"Failed to get activities from Redtail: {e}")
            # Return empty list instead of fallback data
            return []
    
    def _get_email_from_contact(self, contact: Dict) -> Optional[str]:
        """Extract primary email from contact"""
        emails = contact.get("emails", [])
        if emails:
            return emails[0].get("address")
        return None

    def _get_phone_from_contact(self, contact: Dict) -> Optional[str]:
        """Extract primary phone from contact"""
        phones = contact.get("phones", [])
        if phones:
            # Look for primary phone first, otherwise return first phone
            for phone in phones:
                if phone.get("is_primary"):
                    return phone.get("number")
            return phones[0].get("number")
        return None

    def _get_address_from_contact(self, contact: Dict) -> Optional[Dict[str, str]]:
        """Extract primary address from contact"""
        addresses = contact.get("addresses", [])
        if addresses:
            # Look for primary address first, otherwise return first address
            for addr in addresses:
                if addr.get("is_primary"):
                    return {
                        "street": addr.get("address"),
                        "city": addr.get("city"),
                        "state": addr.get("state"),
                        "zip": addr.get("zip")
                    }
            # Return first address if no primary
            addr = addresses[0]
            return {
                "street": addr.get("address"),
                "city": addr.get("city"),
                "state": addr.get("state"),
                "zip": addr.get("zip")
            }
        return None
    
    def get_accounts_from_redtail(self, contact_id: str) -> List[Dict[str, Any]]:
        """Get accounts for a contact from Redtail"""
        # Placeholder - Redtail accounts endpoint would go here
        return []
    
    def sync_contact_to_db(self, contact_data: Dict[str, Any]) -> None:
        """Sync Redtail contact data to local database"""
        # Placeholder for database sync
        pass


# Create singleton instance
_redtail_service_instance = None

def get_redtail_service() -> RedtailService:
    """Get or create the Redtail service singleton"""
    global _redtail_service_instance
    if _redtail_service_instance is None:
        _redtail_service_instance = RedtailService()
    return _redtail_service_instance