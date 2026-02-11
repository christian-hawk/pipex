"""
Lambda function to extract portfolio data from Orion Advisor.
Ported from evexia-dagster/compass_etl/resources/orion_client.py
"""
import json
import requests
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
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

class OrionExtractor:
    """Extract data from Orion Advisor API"""
    
    def __init__(self, credentials: Dict[str, str]):
        self.client_id = credentials['client_id']
        self.client_secret = credentials['client_secret']
        self.base_url = "https://api.orionadvisor.com/api/v2"
        self.token = None
        self.token_expires = None
        
    def authenticate(self) -> str:
        """Get OAuth2 token from Orion"""
        auth_url = "https://api.orionadvisor.com/token"
        
        data = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret
        }
        
        try:
            response = requests.post(auth_url, data=data, timeout=30)
            response.raise_for_status()
            
            token_data = response.json()
            self.token = token_data['access_token']
            
            # Calculate token expiry (typically 3600 seconds)
            expires_in = token_data.get('expires_in', 3600)
            self.token_expires = datetime.utcnow() + timedelta(seconds=expires_in - 60)
            
            logger.info("Successfully authenticated with Orion")
            return self.token
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Authentication failed: {str(e)}")
            raise
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers with current token"""
        if not self.token or datetime.utcnow() >= self.token_expires:
            self.authenticate()
        
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def get_client_portfolio(self, client_id: str) -> Dict[str, Any]:
        """Get portfolio summary for a client"""
        url = f"{self.base_url}/Clients/{client_id}/Portfolio"
        
        response = requests.get(url, headers=self._get_headers(), timeout=30)
        response.raise_for_status()
        
        return response.json()
    
    def get_accounts(self, client_id: str) -> Dict[str, Any]:
        """Get all accounts for a client"""
        url = f"{self.base_url}/Clients/{client_id}/Accounts"
        
        response = requests.get(url, headers=self._get_headers(), timeout=30)
        response.raise_for_status()
        
        return response.json()
    
    def get_account_values(self, account_id: str) -> Dict[str, Any]:
        """Get current values for an account"""
        url = f"{self.base_url}/Portfolio/Accounts/{account_id}/Values"
        
        response = requests.get(url, headers=self._get_headers(), timeout=30)
        response.raise_for_status()
        
        return response.json()
    
    def get_performance(self, client_id: str, start_date: str = None) -> Dict[str, Any]:
        """Get performance data for a client"""
        url = f"{self.base_url}/Portfolio/Clients/{client_id}/Performance"
        
        params = {}
        if start_date:
            params['startDate'] = start_date
        
        response = requests.get(url, headers=self._get_headers(), params=params, timeout=30)
        response.raise_for_status()
        
        return response.json()
    
    def extract_portfolio_data(self, orion_key: str) -> Dict[str, Any]:
        """Extract all Orion data needed for Compass"""
        
        # Get portfolio summary
        portfolio = self.get_client_portfolio(orion_key)
        
        # Get accounts
        accounts = self.get_accounts(orion_key)
        
        # Get performance (YTD)
        current_year = datetime.now().year
        performance = self.get_performance(orion_key, f"{current_year}-01-01")
        
        # Process accounts
        account_details = []
        total_balance = 0
        qualified_balance = 0
        non_qualified_balance = 0
        
        for account in accounts.get('accounts', []):
            account_id = account['accountId']
            
            # Get current values
            values = self.get_account_values(account_id)
            
            account_info = {
                "account_id": account_id,
                "account_name": account['accountName'],
                "account_type": account.get('accountType', ''),
                "account_number": account.get('accountNumber', ''),
                "balance": values.get('currentValue', 0),
                "qualified": self._is_qualified_account(account.get('accountType', '')),
                "owner": account.get('ownerName', '')
            }
            
            account_details.append(account_info)
            total_balance += account_info['balance']
            
            if account_info['qualified']:
                qualified_balance += account_info['balance']
            else:
                non_qualified_balance += account_info['balance']
        
        # Return structured data
        return {
            "aum_total": total_balance,
            "qualified_balance": qualified_balance,
            "non_qualified_balance": non_qualified_balance,
            "account_count": len(account_details),
            "accounts": account_details,
            "performance": {
                "ytd_return": performance.get('ytdReturn'),
                "trailing_1yr": performance.get('trailing1Year'),
                "trailing_3yr": performance.get('trailing3Year')
            },
            "portfolio_summary": portfolio
        }
    
    def _is_qualified_account(self, account_type: str) -> bool:
        """Determine if account is qualified (retirement)"""
        qualified_types = [
            'IRA', 'ROTH', '401K', '403B', 'SEP', 'SIMPLE',
            'TRADITIONAL IRA', 'ROTH IRA', 'ROLLOVER IRA',
            'INHERITED IRA', 'BENEFICIARY IRA'
        ]
        return any(qt in account_type.upper() for qt in qualified_types)


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Lambda handler for Orion data extraction.
    
    Event structure:
    {
        "orion_key": "client_orion_id"
    }
    """
    logger.info(f"Starting Orion extraction with event: {json.dumps(event)}")
    
    try:
        # Check if we should use mock data
        if os.environ.get('USE_MOCK_DATA', 'false').lower() == 'true':
            logger.info("Using mock data as requested")
            event['skip_orion'] = True
        
        # Check if we should skip Orion (for testing or if client has no Orion account)
        if event.get('skip_orion'):
            logger.info("Skipping Orion extraction as requested")
            return {
                "statusCode": 200,
                "source": "orion",
                "data": {
                    "aum_total": 0,
                    "qualified_balance": 0,
                    "non_qualified_balance": 0,
                    "account_count": 0,
                    "accounts": [],
                    "performance": {}
                },
                "skipped": True,
                "request_id": context.aws_request_id
            }
        
        # Get Orion key from event
        orion_key = event.get('orion_key')
        if not orion_key:
            raise ValueError("orion_key is required")
        
        # Get credentials - first try environment variables, then Secrets Manager
        if os.environ.get('ORION_CLIENT_ID'):
            logger.info("Using credentials from environment variables")
            credentials = {
                'client_id': os.environ['ORION_CLIENT_ID'],
                'client_secret': os.environ['ORION_CLIENT_SECRET']
            }
        elif os.environ.get('ORION_SECRET_ARN'):
            logger.info("Getting credentials from Secrets Manager")
            secret_arn = os.environ['ORION_SECRET_ARN']
            client = get_secrets_client()
            if client is None:
                raise RuntimeError("AWS Secrets Manager not available. Use ORION_CLIENT_ID env vars instead.")
            secret_response = client.get_secret_value(SecretId=secret_arn)
            credentials = json.loads(secret_response['SecretString'])
        else:
            logger.warning("No Orion credentials available, using mock data")
            credentials = {'client_id': 'YOUR_ORION_CLIENT_ID', 'client_secret': 'mock'}
        
        # Check if credentials are placeholder/not configured
        if credentials['client_id'] == 'YOUR_ORION_CLIENT_ID':
            logger.warning("Orion credentials not configured, returning mock data")
            return {
                "statusCode": 200,
                "source": "orion",
                "data": {
                    "aum_total": 1062570.00,  # Mock data for Garry Peters
                    "qualified_balance": 847230.00,
                    "non_qualified_balance": 215340.00,
                    "account_count": 2,
                    "accounts": [
                        {
                            "account_id": "IRA-001",
                            "account_name": "Garry Peters IRA",
                            "account_type": "Traditional IRA",
                            "balance": 847230.00,
                            "qualified": True,
                            "owner": "Garry Peters"
                        },
                        {
                            "account_id": "ROTH-001",
                            "account_name": "Kathy Peters Roth IRA",
                            "account_type": "Roth IRA",
                            "balance": 215340.00,
                            "qualified": True,
                            "owner": "Kathy Peters"
                        }
                    ],
                    "performance": {
                        "ytd_return": 0.124,
                        "trailing_1yr": 0.156,
                        "trailing_3yr": 0.089
                    }
                },
                "mock_data": True,
                "request_id": context.aws_request_id
            }
        
        # Initialize extractor
        extractor = OrionExtractor(credentials)
        extractor.authenticate()
        
        logger.info(f"Extracting data for Orion key: {orion_key}")
        
        # Extract portfolio data
        data = extractor.extract_portfolio_data(orion_key)
        
        # Return structured response
        return {
            "statusCode": 200,
            "source": "orion",
            "orion_key": orion_key,
            "data": data,
            "extraction_timestamp": datetime.utcnow().isoformat(),
            "request_id": context.aws_request_id
        }
        
    except Exception as e:
        logger.error(f"Extraction failed: {str(e)}")
        return {
            "statusCode": 500,
            "source": "orion",
            "error": str(e),
            "error_type": type(e).__name__,
            "request_id": context.aws_request_id
        }