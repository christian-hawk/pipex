"""Service layer for Orion Advisor integration."""

import os
import requests
import logging
from typing import Dict, Any, Optional, List
from decimal import Decimal
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger(__name__)

class OrionService:
    """Service for interacting with Orion Advisor API"""
    
    def __init__(self):
        # Get session token from environment or Orion env file
        self.session_token = os.getenv("ORION_SESSION_TOKEN")
        
        if not self.session_token:
            # Try loading from .env.orion file (configurable via ORION_ENV_FILE)
            orion_env_path = os.getenv(
                "ORION_ENV_FILE",
                os.path.join(os.path.dirname(__file__), "..", ".env.orion"),
            )
            if os.path.exists(orion_env_path):
                with open(orion_env_path, 'r') as f:
                    for line in f:
                        if line.startswith('API_TOKEN='):
                            self.session_token = line.split('=', 1)[1].strip()
                            break
        
        # Use the correct base URL from evexia-dagster
        self.base_url = os.getenv("ORION_BASE_URL", "https://api.orionadvisor.com/api/v1")
        self.headers = {}
        
        if not self.session_token:
            logger.warning("Orion session token not configured")
        else:
            self.headers = {
                "accept": "application/json",
                "cancellationToken": "demo",
                "Authorization": f"Session {self.session_token}"
            }
            logger.info("Successfully configured Orion API")
    
    def test_connection(self) -> bool:
        """Test if Orion API is accessible"""
        if not self.session_token:
            logger.warning("Orion not configured, cannot test connection")
            return False
        
        try:
            # Try a simple endpoint that should work if authenticated
            url = f"{self.base_url}/Users/Me"
            response = requests.get(url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                logger.info("Orion API connection successful")
                return True
            else:
                logger.warning(f"Orion API returned status {response.status_code}")
                
                # Try alternate endpoint
                url = f"{self.base_url}/Advisors"
                response = requests.get(url, headers=self.headers, timeout=10)
                
                if response.status_code == 200:
                    logger.info("Orion API connection successful (via Advisors endpoint)")
                    return True
                    
                return False
        except Exception as e:
            logger.error(f"Orion connection test failed: {e}")
            return False
    
    def search_clients(self, email: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search for clients in Orion by email"""
        
        if not self.session_token:
            logger.warning("Orion not configured, returning empty list")
            return []
        
        url = f"{self.base_url}/Clients"
        
        try:
            # Orion client search endpoint
            params = {}
            if email:
                params["search"] = email
            
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            return data if isinstance(data, list) else []
        except Exception as e:
            logger.error(f"Failed to search Orion clients: {e}")
            return []
    
    def get_client_accounts(self, client_id: str) -> List[Dict[str, Any]]:
        """Get accounts for a specific client"""

        if not self.session_token:
            logger.warning("Orion not configured, returning empty list")
            return []

        # Use Portfolio/Clients endpoint like evexia-dagster
        url = f"{self.base_url}/Portfolio/Clients/{client_id}/Accounts"
        params = {
            'onlyActive': False  # Include all accounts
        }

        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()

            data = response.json()
            return data if isinstance(data, list) else []
        except Exception as e:
            logger.error(f"Failed to get Orion accounts for client {client_id}: {e}")
            return []

    def get_account_details(self, account_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed account information including beneficiaries"""

        if not self.session_token:
            logger.warning("Orion not configured, returning None")
            return None

        url = f"{self.base_url}/Accounts/{account_id}"

        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()

            return response.json()
        except Exception as e:
            logger.error(f"Failed to get Orion account details for {account_id}: {e}")
            return None

    def get_account_beneficiaries(self, account_id: str) -> List[Dict[str, Any]]:
        """Get beneficiaries for a specific account"""

        if not self.session_token:
            logger.warning("Orion not configured, returning empty list")
            return []

        # Orion may have beneficiaries at the account level or as separate endpoint
        url = f"{self.base_url}/Accounts/{account_id}/Beneficiaries"

        try:
            response = requests.get(url, headers=self.headers, timeout=30)

            # If endpoint doesn't exist, try getting from account details
            if response.status_code == 404:
                account_details = self.get_account_details(account_id)
                if account_details:
                    # Check for beneficiaries in account details
                    return account_details.get('beneficiaries', [])
                return []

            response.raise_for_status()
            data = response.json()
            return data if isinstance(data, list) else []
        except Exception as e:
            logger.error(f"Failed to get beneficiaries for account {account_id}: {e}")
            return []
    
    def get_household_aum(self, household_id: str) -> Decimal:
        """Get total AUM for a household"""
        
        if not self.session_token:
            logger.warning("Orion not configured, returning 0")
            return Decimal(0)
        
        # Try to get household data
        url = f"{self.base_url}/Households/{household_id}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Look for AUM or total value fields
            aum = data.get("totalValue", data.get("aum", data.get("currentValue", data.get("marketValue", 0))))
            return Decimal(str(aum))
        except Exception as e:
            logger.error(f"Failed to get Orion AUM for household {household_id}: {e}")
            
            # Try alternative: get all accounts for the household
            try:
                accounts_url = f"{self.base_url}/Households/{household_id}/Accounts"
                response = requests.get(accounts_url, headers=self.headers, timeout=30)
                response.raise_for_status()
                
                accounts = response.json()
                if isinstance(accounts, list):
                    total_aum = Decimal(0)
                    for account in accounts:
                        value = account.get("currentValue", account.get("marketValue", account.get("value", 0)))
                        total_aum += Decimal(str(value))
                    return total_aum
            except Exception as e2:
                logger.error(f"Failed to get accounts for household: {e2}")
            
            return Decimal(0)
    
    def get_client_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get client data by email from Orion"""
        
        clients = self.search_clients(email=email)
        if clients:
            # Return first matching client
            return clients[0]
        return None
    
    def get_client_aum(self, email: str) -> Decimal:
        """Get total AUM for a client by email"""

        client = self.get_client_by_email(email)
        if not client:
            return Decimal(0)

        client_id = client.get("id")
        if not client_id:
            return Decimal(0)

        # Get all accounts for the client
        accounts = self.get_client_accounts(client_id)

        total_aum = Decimal(0)
        for account in accounts:
            value = account.get("currentValue", account.get("marketValue", account.get("value", 0)))
            total_aum += Decimal(str(value))

        return total_aum

    def get_client_aum_by_id(self, client_id: str) -> Decimal:
        """Get total AUM for a client by Orion client ID"""

        if not self.session_token:
            logger.warning("Orion not configured, returning 0 AUM")
            return Decimal(0)

        if not client_id:
            return Decimal(0)

        try:
            # Get all accounts for the client
            accounts = self.get_client_accounts(client_id)

            total_aum = Decimal(0)
            for account in accounts:
                # Orion returns currentValue, marketValue, or value
                value = account.get("currentValue", account.get("marketValue", account.get("value", 0)))
                if value:
                    total_aum += Decimal(str(value))

            logger.info(f"Calculated total AUM ${total_aum:,.2f} for Orion client {client_id}")
            return total_aum
        except Exception as e:
            logger.error(f"Failed to get AUM for Orion client {client_id}: {e}")
            return Decimal(0)

# Singleton instance - lazy initialization
_orion_service_instance = None

def get_orion_service():
    global _orion_service_instance
    if _orion_service_instance is None:
        _orion_service_instance = OrionService()
    return _orion_service_instance