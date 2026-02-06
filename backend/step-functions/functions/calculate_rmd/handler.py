"""
Lambda function to calculate Required Minimum Distributions (RMD).
"""
import json
from datetime import datetime
from typing import Dict, Any, Optional
import logging
import os

# Setup logging
logger = logging.getLogger()
logger.setLevel(os.environ.get('LOG_LEVEL', 'INFO'))

# IRS Uniform Lifetime Table (simplified)
RMD_TABLE = {
    72: 27.4,
    73: 26.5,
    74: 25.5,
    75: 24.6,
    76: 23.7,
    77: 22.9,
    78: 22.0,
    79: 21.1,
    80: 20.2,
    81: 19.4,
    82: 18.5,
    83: 17.7,
    84: 16.8,
    85: 16.0,
    86: 15.2,
    87: 14.4,
    88: 13.7,
    89: 12.9,
    90: 12.2,
    91: 11.5,
    92: 10.8,
    93: 10.1,
    94: 9.5,
    95: 8.9
}

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Calculate RMD based on client age and qualified account balances.
    
    Event structure:
    {
        "calculations_input": {
            "client_dob": "1953-08-27",
            "spouse_dob": "1957-04-02",
            "qualified_balance": 847230.00,
            "accounts": [...]
        }
    }
    """
    logger.info("Starting RMD calculations")
    
    try:
        calc_input = event.get('calculations_input', {})
        
        # Get client age
        client_age = calculate_age(calc_input.get('client_dob'))
        spouse_age = calculate_age(calc_input.get('spouse_dob'))
        
        # Get qualified balance
        qualified_balance = calc_input.get('qualified_balance', 0)
        
        # Calculate RMD
        rmd_results = {
            "client_age": client_age,
            "spouse_age": spouse_age,
            "qualified_balance": qualified_balance,
            "rmd_required": False,
            "rmd_amount": 0,
            "distribution_factor": None
        }
        
        # RMD is required at age 73 (SECURE Act 2.0)
        if client_age and client_age >= 73:
            rmd_results['rmd_required'] = True
            
            # Get distribution factor from table
            factor = get_distribution_factor(client_age)
            rmd_results['distribution_factor'] = factor
            
            if factor and qualified_balance > 0:
                rmd_amount = qualified_balance / factor
                rmd_results['rmd_amount'] = round(rmd_amount, 2)
                
                logger.info(f"RMD calculated: ${rmd_amount:,.2f} "
                          f"(Balance: ${qualified_balance:,.2f}, Factor: {factor})")
        
        # Add additional calculations
        rmd_results['calculations'] = {
            "monthly_rmd": round(rmd_results['rmd_amount'] / 12, 2) if rmd_results['rmd_amount'] > 0 else 0,
            "quarterly_rmd": round(rmd_results['rmd_amount'] / 4, 2) if rmd_results['rmd_amount'] > 0 else 0,
            "tax_estimate_20pct": round(rmd_results['rmd_amount'] * 0.20, 2) if rmd_results['rmd_amount'] > 0 else 0,
            "tax_estimate_25pct": round(rmd_results['rmd_amount'] * 0.25, 2) if rmd_results['rmd_amount'] > 0 else 0
        }
        
        return {
            "statusCode": 200,
            "rmd_calculations": rmd_results,
            "calculation_timestamp": datetime.utcnow().isoformat(),
            "request_id": context.aws_request_id if context else "local-test"
        }
        
    except Exception as e:
        logger.error(f"RMD calculation failed: {str(e)}")
        return {
            "statusCode": 500,
            "error": str(e),
            "error_type": type(e).__name__,
            "request_id": context.aws_request_id if context else "local-test"
        }


def calculate_age(date_of_birth: str) -> Optional[int]:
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


def get_distribution_factor(age: int) -> Optional[float]:
    """Get RMD distribution factor based on age"""
    if age < 72:
        return None
    elif age > 95:
        # For ages above 95, use a conservative estimate
        return 8.5
    else:
        return RMD_TABLE.get(age, None)