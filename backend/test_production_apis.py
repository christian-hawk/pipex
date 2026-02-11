import sys
import os
sys.path.append('/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia/backend')

from src.services.redtail_service import RedtailService
from src.services.orion_service import OrionService
import json

print("\n" + "="*80)
print("TESTING APIS WITH PRODUCTION CREDENTIALS FROM EVEXIA-DAGSTER")
print("="*80)

# Test Redtail with production credentials
print("\n1. REDTAIL API TEST (Production)")
print("-"*40)

try:
    redtail = RedtailService()
    
    # Search for some contacts
    print("Testing Redtail contact search...")
    contacts = redtail.search_contacts(name="Peters")
    
    if contacts:
        print(f"✅ Found {len(contacts)} contacts with 'Peters'")
        for i, contact in enumerate(contacts[:3]):
            print(f"   {i+1}. {contact.get('full_name')} (ID: {contact.get('id')})")
    else:
        print("⚠️ No Peters contacts found, trying general search...")
        contacts = redtail.search_contacts()
        if contacts:
            print(f"✅ Found {len(contacts)} total contacts")
            
    # Test activities
    print("\nTesting Redtail activities...")
    activities = redtail.get_contact_activities("7136")
    print(f"{'✅' if activities else '⚠️'} Found {len(activities)} activities")
    
except Exception as e:
    print(f"❌ Redtail test failed: {e}")

# Test Orion with production token
print("\n\n2. ORION API TEST (Production)")  
print("-"*40)

try:
    orion = OrionService()
    
    # Test connection
    print("Testing Orion connection...")
    if orion.test_connection():
        print("✅ Orion API connected successfully")
        
        # Try to list some clients
        print("\nSearching for clients...")
        clients = orion.search_clients()
        
        if clients:
            print(f"✅ Found {len(clients)} clients in Orion")
            for i, client in enumerate(clients[:3]):
                name = client.get('name', client.get('clientName', client.get('Name', 'Unknown')))
                id = client.get('id', client.get('clientId', client.get('Id', 'N/A')))
                print(f"   {i+1}. {name} (ID: {id})")
        else:
            print("⚠️ No clients found (may need different search parameters)")
    else:
        print("❌ Orion connection failed")
        print("   - Check if token is expired")
        print("   - Verify base URL is correct")
        
except Exception as e:
    print(f"❌ Orion test failed: {e}")

print("\n" + "="*80)
print("API CONFIGURATION STATUS")
print("="*80)

print("""
REDTAIL:
- API Key: 62888bde-f4db-49b4-92f4-f3c739e5f646 (Production)
- Username: TeammateAI
- Base URL: https://crm.redtailtechnology.com/api/public/v1

ORION:
- Base URL: https://api.orionadvisor.com/api/v1 (Corrected from evexia-dagster)
- Token: Loaded from .env.orion (copied from evexia-dagster)

NEXT STEPS:
1. If Orion still fails, the token may be expired (check expiration in JWT)
2. Redtail should work with production credentials
3. Activities are limited to those created by TeammateAI user
""")
