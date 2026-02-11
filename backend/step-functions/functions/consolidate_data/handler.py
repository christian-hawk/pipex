"""
Lambda function to consolidate data from Redtail and Orion.
"""
import json
from datetime import datetime
from typing import Dict, Any, List
import logging
import os

# Setup logging
logger = logging.getLogger()
logger.setLevel(os.environ.get('LOG_LEVEL', 'INFO'))

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Consolidate data from multiple extraction sources.
    
    Event structure:
    {
        "extractionResults": [
            {"redtail": {...}},
            {"orion": {...}}
        ],
        "meeting_id": "meeting-123",
        "trigger_type": "manual"
    }
    """
    logger.info(f"Starting data consolidation")
    
    try:
        extraction_results = event.get('extractionResults', [])
        
        # Initialize consolidated data structure
        consolidated = {
            "demographics": {},
            "accounts": [],
            "calculations_input": {},
            "metadata": {
                "meeting_id": event.get('meeting_id'),
                "trigger_type": event.get('trigger_type', 'manual'),
                "consolidation_timestamp": datetime.utcnow().isoformat()
            }
        }
        
        # Process Redtail data
        redtail_data = {}
        for result in extraction_results:
            if 'redtail' in result:
                redtail_result = result['redtail']
                if redtail_result.get('statusCode') == 200:
                    redtail_data = redtail_result.get('data', {})
                    consolidated['demographics'] = {
                        # Basic Information
                        "client_name": redtail_data.get('client_name'),
                        "spouse_name": redtail_data.get('spouse_name'),
                        "client_dob": redtail_data.get('client_dob'),
                        "spouse_dob": redtail_data.get('spouse_dob'),
                        "phone": redtail_data.get('phone'),
                        "email": redtail_data.get('email'),
                        "address": redtail_data.get('address'),
                        "client_since": redtail_data.get('client_since'),

                        # Phase 1 Fields - Demographics & Advisors
                        "referral_source": redtail_data.get('referral_source'),
                        "marital_status": redtail_data.get('marital_status'),
                        "gender": redtail_data.get('gender'),
                        "referred_by": redtail_data.get('referred_by'),
                        "servicing_advisor": redtail_data.get('servicing_advisor'),
                        "writing_advisor": redtail_data.get('writing_advisor'),

                        # Important Information
                        "emergency_contact": redtail_data.get('emergency_contact'),
                        "trusted_contact": redtail_data.get('trusted_contact'),
                        "poa_financial": redtail_data.get('poa_financial'),
                        "poa_healthcare": redtail_data.get('poa_healthcare'),
                        "beneficiaries": redtail_data.get('beneficiaries'),
                        "estate_docs_location": redtail_data.get('estate_docs_location'),

                        # Professional Team
                        "cpa_name": redtail_data.get('cpa_name'),
                        "attorney_name": redtail_data.get('attorney_name'),
                        "insurance_agent": redtail_data.get('insurance_agent'),

                        # Servicing
                        "last_review_date": redtail_data.get('last_review_date'),
                        "next_review_date": redtail_data.get('next_review_date'),

                        # Notes and Status
                        "notes": redtail_data.get('notes'),
                        "tags": redtail_data.get('tags', []),
                        "category": redtail_data.get('category'),
                        "status": redtail_data.get('status'),

                        # Phase 3: Family relationships
                        "family_members": redtail_data.get('family_members', []),
                        "spouse_from_family": redtail_data.get('spouse_from_family'),

                        # Phase 4: Recent notes
                        "recent_notes": redtail_data.get('recent_notes', [])
                    }
                    
                    # Store raw data for reference
                    consolidated['raw_redtail'] = redtail_result.get('raw_data', {})
                else:
                    logger.error(f"Redtail extraction failed: {redtail_result.get('error')}")
                break
        
        # Process Orion data
        orion_data = {}
        for result in extraction_results:
            if 'orion' in result:
                orion_result = result['orion']
                if orion_result.get('statusCode') == 200:
                    orion_data = orion_result.get('data', {})
                    consolidated['accounts'] = orion_data.get('accounts', [])
                    consolidated['portfolio'] = {
                        "aum_total": orion_data.get('aum_total', 0),
                        "qualified_balance": orion_data.get('qualified_balance', 0),
                        "non_qualified_balance": orion_data.get('non_qualified_balance', 0),
                        "account_count": orion_data.get('account_count', 0),
                        "performance": orion_data.get('performance', {})
                    }
                    
                    # Store raw data for reference
                    consolidated['raw_orion'] = orion_data.get('portfolio_summary', {})
                else:
                    logger.warning(f"Orion extraction failed or skipped: {orion_result.get('error')}")
                break
        
        # Prepare data for calculations
        consolidated['calculations_input'] = {
            "client_dob": consolidated['demographics'].get('client_dob'),
            "spouse_dob": consolidated['demographics'].get('spouse_dob'),
            "accounts": consolidated.get('accounts', []),
            "total_balance": consolidated.get('portfolio', {}).get('aum_total', 0),
            "qualified_balance": consolidated.get('portfolio', {}).get('qualified_balance', 0)
        }
        
        # Add calculated fields (age calculations)
        if consolidated['demographics'].get('client_dob'):
            consolidated['demographics']['client_age'] = calculate_age(
                consolidated['demographics']['client_dob']
            )
        
        if consolidated['demographics'].get('spouse_dob'):
            consolidated['demographics']['spouse_age'] = calculate_age(
                consolidated['demographics']['spouse_dob']
            )
        
        # Count successfully extracted fields
        field_count = count_populated_fields(consolidated['demographics'])
        logger.info(f"Successfully consolidated {field_count} fields from Redtail")
        logger.info(f"Found {len(consolidated['accounts'])} accounts from Orion")
        
        return {
            "statusCode": 200,
            "consolidatedData": consolidated,
            "field_count": field_count,
            "sources": {
                "redtail": bool(redtail_data),
                "orion": bool(orion_data)
            },
            "request_id": context.aws_request_id if context else "local-test"
        }
        
    except Exception as e:
        logger.error(f"Consolidation failed: {str(e)}")
        return {
            "statusCode": 500,
            "error": str(e),
            "error_type": type(e).__name__,
            "request_id": context.aws_request_id if context else "local-test"
        }


def calculate_age(date_of_birth: str) -> int:
    """Calculate age from date of birth string"""
    try:
        if not date_of_birth:
            return None
        
        # Parse date (handle various formats)
        if 'T' in date_of_birth:
            dob = datetime.fromisoformat(date_of_birth.split('T')[0])
        else:
            dob = datetime.strptime(date_of_birth, '%Y-%m-%d')
        
        today = datetime.today()
        age = today.year - dob.year
        
        # Adjust if birthday hasn't occurred this year
        if (today.month, today.day) < (dob.month, dob.day):
            age -= 1
        
        return age
    except Exception as e:
        logger.warning(f"Could not calculate age from {date_of_birth}: {e}")
        return None


def count_populated_fields(data: Dict) -> int:
    """Count non-null fields in the data"""
    count = 0
    for key, value in data.items():
        if value is not None and value != "" and value != []:
            count += 1
    return count