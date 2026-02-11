import os
import sys
sys.path.insert(0, 'backend')
from src.services.orion_service import get_orion_service

print("Testing Orion API directly with client ID 340...")
print("=" * 60)

orion = get_orion_service()

print(f"\n1. Session token configured: {bool(orion.session_token)}")
print(f"   Base URL: {orion.base_url}")

print(f"\n2. Testing connection...")
connected = orion.test_connection()
print(f"   Connection test: {'✓ SUCCESS' if connected else '✗ FAILED'}")

print(f"\n3. Fetching accounts for client 340...")
try:
    accounts = orion.get_client_accounts("340")
    print(f"   Found {len(accounts)} accounts")
    
    if accounts:
        print("\n   Account Details:")
        for acc in accounts[:5]:  # Show first 5
            name = acc.get('name', 'Unknown')
            value = acc.get('marketValue', acc.get('value', 0))
            print(f"     - {name}: ${value:,.2f}")
    else:
        print("   No accounts returned")
        
    print(f"\n4. Calculating total AUM...")
    aum = orion.get_client_aum_by_id("340")
    print(f"   Total AUM: ${aum:,.2f}")
    
except Exception as e:
    print(f"   Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
