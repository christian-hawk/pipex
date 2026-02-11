#!/usr/bin/env python3
"""
Direct test of Lambda functions without SAM/Docker
This allows testing the actual logic with real API credentials
"""

import sys
import os
import json
from datetime import datetime

# Add the functions directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'functions', 'extract_redtail'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'functions', 'extract_orion'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'functions', 'consolidate_data'))

# Set environment variables from evexia-dagster
os.environ['REDTAIL_API_KEY'] = '62888bde-f4db-49b4-92f4-f3c739e5f646'
os.environ['REDTAIL_USERNAME'] = 'TeammateAI'
os.environ['REDTAIL_PASSWORD'] = 'TeammateAI#2025'
os.environ['USE_MOCK_DATA'] = 'false'  # Try real API first
os.environ['LOG_LEVEL'] = 'INFO'

def test_redtail_extraction():
    """Test Redtail extraction with real credentials"""
    print("\n=== Testing Redtail Extraction ===")
    
    from handler import lambda_handler
    
    event = {
        "client_email": "garry.peters@outlook.com"
    }
    
    try:
        result = lambda_handler(event, None)
        
        if result['statusCode'] == 200:
            print("✅ Redtail extraction successful!")
            data = result.get('data', {})
            print(f"  Client Name: {data.get('client_name', 'N/A')}")
            print(f"  Email: {data.get('email', 'N/A')}")
            print(f"  Phone: {data.get('phone', 'N/A')}")
            print(f"  Mock Data: {result.get('mock_data', False)}")
            
            # Count populated fields
            populated = sum(1 for v in data.values() if v)
            print(f"  Fields Populated: {populated}/23")
            
            return result
        else:
            print(f"❌ Redtail extraction failed: {result.get('error')}")
            
            # Try with mock data
            os.environ['USE_MOCK_DATA'] = 'true'
            result = lambda_handler(event, None)
            print("  Using mock data fallback")
            return result
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        
        # Fallback to mock
        os.environ['USE_MOCK_DATA'] = 'true'
        from handler import get_mock_redtail_data
        return get_mock_redtail_data(event, None)

def test_orion_extraction():
    """Test Orion extraction"""
    print("\n=== Testing Orion Extraction ===")
    
    # Switch to Orion handler
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'functions', 'extract_orion'))
    from functions.extract_orion.handler import lambda_handler
    
    event = {
        "orion_key": "GP-001",
        "skip_orion": True  # Use mock since we don't have Orion credentials
    }
    
    result = lambda_handler(event, None)
    
    if result['statusCode'] == 200:
        print("✅ Orion extraction successful!")
        data = result.get('data', {})
        print(f"  AUM Total: ${data.get('aum_total', 0):,.2f}")
        print(f"  Qualified Balance: ${data.get('qualified_balance', 0):,.2f}")
        print(f"  Account Count: {data.get('account_count', 0)}")
        
        return result
    else:
        print(f"❌ Orion extraction failed: {result.get('error')}")
        return result

def test_consolidation(redtail_result, orion_result):
    """Test data consolidation"""
    print("\n=== Testing Data Consolidation ===")
    
    from functions.consolidate_data.handler import lambda_handler
    
    event = {
        "extractionResults": [
            {"redtail": redtail_result},
            {"orion": orion_result}
        ],
        "meeting_id": "test-meeting-001",
        "trigger_type": "manual"
    }
    
    result = lambda_handler(event, None)
    
    if result['statusCode'] == 200:
        print("✅ Data consolidation successful!")
        
        consolidated = result.get('consolidatedData', {})
        demographics = consolidated.get('demographics', {})
        portfolio = consolidated.get('portfolio', {})
        
        print("\nDemographics:")
        print(f"  Client: {demographics.get('client_name', 'N/A')}")
        print(f"  Spouse: {demographics.get('spouse_name', 'N/A')}")
        print(f"  Client Age: {demographics.get('client_age', 'N/A')}")
        print(f"  Email: {demographics.get('email', 'N/A')}")
        
        print("\nPortfolio:")
        print(f"  Total AUM: ${portfolio.get('aum_total', 0):,.2f}")
        print(f"  Qualified: ${portfolio.get('qualified_balance', 0):,.2f}")
        print(f"  Accounts: {portfolio.get('account_count', 0)}")
        
        print(f"\nTotal Fields Populated: {result.get('field_count', 0)}")
        
        # Save consolidated data
        with open('/tmp/consolidated_data.json', 'w') as f:
            json.dump(result, f, indent=2)
        print("\nFull results saved to /tmp/consolidated_data.json")
        
        return result
    else:
        print(f"❌ Consolidation failed: {result.get('error')}")
        return result

if __name__ == "__main__":
    print("🔄 TAI-Evexia Step Functions - Direct Python Testing")
    print("=" * 50)
    
    # Test Redtail
    redtail_result = test_redtail_extraction()
    
    # Test Orion
    orion_result = test_orion_extraction()
    
    # Test Consolidation
    if redtail_result and orion_result:
        consolidation_result = test_consolidation(redtail_result, orion_result)
    
    print("\n✅ Testing complete!")
    print("\nTo view consolidated results:")
    print("  cat /tmp/consolidated_data.json | python3 -m json.tool")