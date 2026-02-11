#!/usr/bin/env python3
"""
End-to-end test of Step Functions implementation
"""

import sys
import os
import json
from datetime import datetime

# Add function directories to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'functions', 'extract_redtail'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'functions', 'extract_orion'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'functions', 'consolidate_data'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'functions', 'calculate_rmd'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'functions', 'store_data'))

# Set environment variables
os.environ['REDTAIL_API_KEY'] = '62888bde-f4db-49b4-92f4-f3c739e5f646'
os.environ['REDTAIL_USERNAME'] = 'TeammateAI'
os.environ['REDTAIL_PASSWORD'] = 'TeammateAI#2025'
os.environ['USE_MOCK_DATA'] = 'false'  # Use real Redtail, mock Orion
os.environ['ORION_CLIENT_ID'] = 'mock'
os.environ['ORION_CLIENT_SECRET'] = 'mock'
os.environ['LOG_LEVEL'] = 'INFO'

class Context:
    """Mock Lambda context"""
    aws_request_id = "test-" + datetime.utcnow().strftime('%Y%m%d-%H%M%S')

def test_step_1_redtail():
    """Step 1: Extract Redtail Data"""
    print("\n🔵 Step 1: Extract Redtail Data")
    print("-" * 40)
    
    from functions.extract_redtail.handler import lambda_handler as redtail_handler
    
    event = {"client_id": "9214"}
    result = redtail_handler(event, Context())
    
    if result['statusCode'] == 200:
        print("✅ Redtail extraction successful")
        data = result.get('data', {})
        print(f"  Client: {data.get('client_name')}")
        print(f"  Status: {data.get('status')}")
        print(f"  Category: {data.get('category')}")
        return result
    else:
        print(f"❌ Redtail extraction failed: {result.get('error')}")
        return None

def test_step_2_orion():
    """Step 2: Extract Orion Data"""
    print("\n🔵 Step 2: Extract Orion Data")
    print("-" * 40)
    
    from functions.extract_orion.handler import lambda_handler as orion_handler
    
    event = {"orion_key": "GP-001", "skip_orion": True}
    result = orion_handler(event, Context())
    
    if result['statusCode'] == 200:
        print("✅ Orion extraction successful (mock data)")
        data = result.get('data', {})
        print(f"  AUM Total: ${data.get('aum_total', 0):,.2f}")
        print(f"  Qualified: ${data.get('qualified_balance', 0):,.2f}")
        print(f"  Accounts: {data.get('account_count', 0)}")
        return result
    else:
        print(f"❌ Orion extraction failed: {result.get('error')}")
        return None

def test_step_3_consolidate(redtail_result, orion_result):
    """Step 3: Consolidate Data"""
    print("\n🔵 Step 3: Consolidate Data")
    print("-" * 40)
    
    from functions.consolidate_data.handler import lambda_handler as consolidate_handler
    
    event = {
        "extractionResults": [
            {"redtail": redtail_result},
            {"orion": orion_result}
        ],
        "meeting_id": "test-e2e-001",
        "trigger_type": "test"
    }
    
    result = consolidate_handler(event, Context())
    
    if result['statusCode'] == 200:
        print("✅ Data consolidation successful")
        consolidated = result.get('consolidatedData', {})
        print(f"  Demographics fields: {len(consolidated.get('demographics', {}))}")
        print(f"  Portfolio accounts: {len(consolidated.get('accounts', []))}")
        print(f"  Total fields: {result.get('field_count', 0)}")
        return result
    else:
        print(f"❌ Consolidation failed: {result.get('error')}")
        return None

def test_step_4_calculate_rmd(consolidation_result):
    """Step 4: Calculate RMD (if applicable)"""
    print("\n🔵 Step 4: Calculate RMD")
    print("-" * 40)
    
    from functions.calculate_rmd.handler import lambda_handler as rmd_handler
    
    if not consolidation_result:
        print("⏭️  Skipping - no consolidation data")
        return None
    
    calc_input = consolidation_result.get('consolidatedData', {}).get('calculations_input', {})
    
    # Add sample DOB for testing (age 71, no RMD required)
    calc_input['client_dob'] = '1953-08-27'  # Age 71
    calc_input['qualified_balance'] = 847230.00
    
    event = {"calculations_input": calc_input}
    result = rmd_handler(event, Context())
    
    if result['statusCode'] == 200:
        print("✅ RMD calculation successful")
        rmd = result.get('rmd_calculations', {})
        print(f"  Client Age: {rmd.get('client_age')}")
        print(f"  RMD Required: {rmd.get('rmd_required')}")
        if rmd.get('rmd_required'):
            print(f"  RMD Amount: ${rmd.get('rmd_amount', 0):,.2f}")
        return result
    else:
        print(f"❌ RMD calculation failed: {result.get('error')}")
        return None

def test_step_5_store(consolidation_result):
    """Step 5: Store Data"""
    print("\n🔵 Step 5: Store Data")
    print("-" * 40)
    
    from functions.store_data.handler import lambda_handler as store_handler
    
    if not consolidation_result:
        print("⏭️  Skipping - no data to store")
        return None
    
    event = {"compass_data": consolidation_result}
    result = store_handler(event, Context())
    
    if result['statusCode'] == 200:
        print("✅ Data storage successful")
        print(f"  Location: {result.get('storage_location')}")
        print(f"  Hash: {result.get('data_hash')}")
        return result
    else:
        print(f"❌ Storage failed: {result.get('error')}")
        return None

def main():
    print("🚀 TAI-Evexia Step Functions - End-to-End Test")
    print("=" * 50)
    
    # Test Step 1: Redtail
    redtail_result = test_step_1_redtail()
    
    # Test Step 2: Orion
    orion_result = test_step_2_orion()
    
    # Test Step 3: Consolidate
    consolidation_result = None
    if redtail_result and orion_result:
        consolidation_result = test_step_3_consolidate(redtail_result, orion_result)
    
    # Test Step 4: Calculate RMD
    rmd_result = None
    if consolidation_result:
        rmd_result = test_step_4_calculate_rmd(consolidation_result)
    
    # Test Step 5: Store Data
    storage_result = None
    if consolidation_result:
        storage_result = test_step_5_store(consolidation_result)
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary:")
    print(f"  ✅ Redtail Extraction: {'Success' if redtail_result else 'Failed'}")
    print(f"  ✅ Orion Extraction: {'Success' if orion_result else 'Failed'}")
    print(f"  ✅ Data Consolidation: {'Success' if consolidation_result else 'Failed'}")
    print(f"  ✅ RMD Calculation: {'Success' if rmd_result else 'Failed'}")
    print(f"  ✅ Data Storage: {'Success' if storage_result else 'Failed'}")
    
    all_passed = all([redtail_result, orion_result, consolidation_result, rmd_result, storage_result])
    
    if all_passed:
        print("\n🎉 All tests passed! Step Functions implementation is ready!")
        print("\n📝 Next steps:")
        print("  1. Deploy to AWS: sam deploy --guided")
        print("  2. Test API endpoint")
        print("  3. Monitor in Step Functions console")
        
        # Save final output
        final_output = {
            "test_timestamp": datetime.utcnow().isoformat(),
            "all_tests_passed": True,
            "consolidated_data": consolidation_result.get('consolidatedData', {}) if consolidation_result else {},
            "rmd_calculations": rmd_result.get('rmd_calculations', {}) if rmd_result else {}
        }
        
        with open('/tmp/step_functions_e2e_result.json', 'w') as f:
            json.dump(final_output, f, indent=2)
        
        print(f"\n💾 Full results saved to /tmp/step_functions_e2e_result.json")
    else:
        print("\n⚠️ Some tests failed. Check the output above.")
    
    return all_passed

if __name__ == "__main__":
    success = main()