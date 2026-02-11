#!/usr/bin/env python3
"""
Test Lambda functions via SAM Local
"""

import boto3
import json
from datetime import datetime

# Create Lambda client pointing to SAM Local
lambda_client = boto3.client(
    'lambda',
    endpoint_url='http://localhost:3001',
    region_name='us-east-1',
    aws_access_key_id='test',
    aws_secret_access_key='test'
)

def test_redtail_lambda():
    """Test Redtail Lambda through SAM"""
    print("🚀 Testing Redtail Lambda via SAM Local")
    print("=" * 50)
    
    event = {
        "client_id": "9214"  # Trust entity from our test
    }
    
    try:
        response = lambda_client.invoke(
            FunctionName='dev-extract-redtail-data',
            InvocationType='RequestResponse',
            Payload=json.dumps(event)
        )
        
        result = json.loads(response['Payload'].read())
        
        if result.get('statusCode') == 200:
            print("✅ Redtail extraction successful via SAM!")
            data = result.get('data', {})
            print(f"\nExtracted data:")
            print(f"  Client: {data.get('client_name')}")
            print(f"  Status: {data.get('status')}")
            print(f"  Category: {data.get('category')}")
            print(f"  Client Since: {data.get('client_since')}")
            
            # Count populated fields
            populated = sum(1 for v in data.values() if v)
            print(f"\n📊 Fields Populated: {populated}/23")
            
            return result
        else:
            print(f"❌ Extraction failed: {result.get('error')}")
            return None
            
    except Exception as e:
        print(f"❌ SAM invocation error: {e}")
        return None

def test_orion_lambda():
    """Test Orion Lambda through SAM (with mock data)"""
    print("\n🚀 Testing Orion Lambda via SAM Local")
    print("=" * 50)
    
    event = {
        "orion_key": "GP-001",
        "skip_orion": True  # Use mock data
    }
    
    try:
        response = lambda_client.invoke(
            FunctionName='dev-extract-orion-data',
            InvocationType='RequestResponse',
            Payload=json.dumps(event)
        )
        
        result = json.loads(response['Payload'].read())
        
        if result.get('statusCode') == 200:
            print("✅ Orion extraction successful via SAM!")
            data = result.get('data', {})
            print(f"\nExtracted portfolio data:")
            print(f"  AUM Total: ${data.get('aum_total', 0):,.2f}")
            print(f"  Qualified: ${data.get('qualified_balance', 0):,.2f}")
            print(f"  Accounts: {data.get('account_count', 0)}")
            
            return result
        else:
            print(f"❌ Extraction failed: {result.get('error')}")
            return None
            
    except Exception as e:
        print(f"❌ SAM invocation error: {e}")
        return None

def test_consolidation_lambda(redtail_data, orion_data):
    """Test Consolidation Lambda through SAM"""
    print("\n🚀 Testing Consolidation Lambda via SAM Local")
    print("=" * 50)
    
    event = {
        "extractionResults": [
            {"redtail": redtail_data},
            {"orion": orion_data}
        ],
        "meeting_id": "sam-test-001",
        "trigger_type": "sam_local"
    }
    
    try:
        response = lambda_client.invoke(
            FunctionName='dev-consolidate-compass-data',
            InvocationType='RequestResponse',
            Payload=json.dumps(event)
        )
        
        result = json.loads(response['Payload'].read())
        
        if result.get('statusCode') == 200:
            print("✅ Consolidation successful via SAM!")
            
            consolidated = result.get('consolidatedData', {})
            demographics = consolidated.get('demographics', {})
            portfolio = consolidated.get('portfolio', {})
            
            print("\n📋 Consolidated Demographics:")
            print(f"  Client: {demographics.get('client_name')}")
            print(f"  Status: {demographics.get('status')}")
            
            print("\n💰 Consolidated Portfolio:")
            print(f"  Total AUM: ${portfolio.get('aum_total', 0):,.2f}")
            print(f"  Accounts: {portfolio.get('account_count', 0)}")
            
            print(f"\n📊 Total Fields: {result.get('field_count', 0)}")
            
            # Save full result
            output_file = '/tmp/sam_consolidated_result.json'
            with open(output_file, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"\n💾 Full results saved to {output_file}")
            
            return result
        else:
            print(f"❌ Consolidation failed: {result.get('error')}")
            return None
            
    except Exception as e:
        print(f"❌ SAM invocation error: {e}")
        return None

if __name__ == "__main__":
    print("🔄 TAI-Evexia Step Functions - SAM Local Testing")
    print("=" * 50)
    
    # Test Redtail
    redtail_result = test_redtail_lambda()
    
    # Test Orion
    orion_result = test_orion_lambda()
    
    # Test Consolidation
    if redtail_result and orion_result:
        consolidation_result = test_consolidation_lambda(redtail_result, orion_result)
        
        if consolidation_result:
            print("\n✅ All Lambda functions tested successfully via SAM Local!")
            print("\n🎉 Ready to deploy Step Functions to AWS!")
    else:
        print("\n⚠️ Some tests failed. Check the output above.")