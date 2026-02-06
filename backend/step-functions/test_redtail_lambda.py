#!/usr/bin/env python3
"""
Test the updated Redtail Lambda function with real credentials
"""

import sys
import os
import json
from datetime import datetime

# Add the functions directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'functions', 'extract_redtail'))

# Set environment variables from evexia-dagster
os.environ['REDTAIL_API_KEY'] = '62888bde-f4db-49b4-92f4-f3c739e5f646'
os.environ['REDTAIL_USERNAME'] = 'TeammateAI'
os.environ['REDTAIL_PASSWORD'] = 'TeammateAI#2025'
os.environ['USE_MOCK_DATA'] = 'false'  # Use real API
os.environ['LOG_LEVEL'] = 'INFO'

def test_redtail_lambda():
    """Test Redtail Lambda handler with real credentials"""
    print("🚀 Testing Redtail Lambda Function")
    print("=" * 50)
    
    from handler import lambda_handler
    
    # Create a mock context object
    class Context:
        aws_request_id = "test-request-123"
    
    context = Context()
    
    # Test with contact ID from our successful test
    event = {
        "client_id": "9214"  # Contact ID from test data
    }
    
    print(f"\n📋 Test Event: {json.dumps(event, indent=2)}")
    
    try:
        result = lambda_handler(event, context)
        
        print(f"\n📊 Response Status: {result.get('statusCode')}")
        
        if result['statusCode'] == 200:
            print("✅ Lambda execution successful!")
            
            # Display extracted data
            data = result.get('data', {})
            print(f"\n📁 Extracted Fields:")
            for key, value in data.items():
                if value:
                    if isinstance(value, list):
                        print(f"  {key}: {value[:100]}...")
                    else:
                        print(f"  {key}: {str(value)[:100]}")
            
            # Count populated fields
            populated = sum(1 for v in data.values() if v)
            total_fields = len(data)
            print(f"\n📊 Fields Populated: {populated}/{total_fields}")
            
            # Save full result
            output_file = '/tmp/redtail_lambda_result.json'
            with open(output_file, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"\n💾 Full results saved to {output_file}")
            
            return result
            
        else:
            print(f"❌ Lambda failed: {result.get('error')}")
            print(f"  Error Type: {result.get('error_type')}")
            return result
            
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    result = test_redtail_lambda()
    
    if result and result.get('statusCode') == 200:
        print("\n🎉 Redtail Lambda is working correctly with real credentials!")
        print("\nNext steps:")
        print("  1. Test Orion Lambda (with mock data)")
        print("  2. Test Consolidation Lambda")
        print("  3. Run full Step Functions flow")
    else:
        print("\n⚠️ Check the errors above and fix any issues")