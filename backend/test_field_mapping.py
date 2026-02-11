import sys
import os
sys.path.append('/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia/backend')

from src.services.redtail_service import RedtailService
from src.services.orion_service import OrionService
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def analyze_field_mapping():
    print("\n" + "="*80)
    print("FIELD MAPPING ANALYSIS")
    print("="*80)
    
    # Test Redtail
    print("\n1. REDTAIL API FIELD MAPPING")
    print("-"*40)
    
    try:
        redtail = RedtailService()
        
        # Search for Peters
        print("\nSearching for 'Peters' contacts...")
        contacts = redtail.search_contacts(name="Peters")
        
        if contacts:
            print(f"Found {len(contacts)} contacts")
            
            # Show raw structure of first contact
            first_contact = contacts[0]
            print("\nRaw contact search result fields:")
            for key, value in first_contact.items():
                print(f"  - {key}: {type(value).__name__} = {str(value)[:50]}...")
            
            # Get detailed contact
            contact_id = first_contact.get("id")
            if contact_id:
                print(f"\nFetching detailed contact for ID {contact_id}...")
                detailed = redtail.get_contact(contact_id)
                
                if detailed:
                    print("\nDetailed contact fields available:")
                    for key, value in detailed.items():
                        if value:  # Only show non-empty fields
                            print(f"  - {key}: {type(value).__name__} = {str(value)[:50]}...")
                
                # Check what we're trying to map
                print("\nFields we're trying to extract:")
                expected_fields = [
                    "first_name", "last_name", "full_name", "company_name",
                    "email", "phone", "date_of_birth", "address"
                ]
                
                for field in expected_fields:
                    value = detailed.get(field) or first_contact.get(field)
                    status = "✓" if value else "✗"
                    print(f"  {status} {field}: {value if value else 'NOT FOUND'}")
        else:
            print("No contacts found")
            
        # Check activities
        print("\n\nChecking activity structure...")
        activities = redtail.get_contact_activities("7136")  # Peters contact ID from test
        
        if activities:
            print(f"Found {len(activities)} activities")
            first_activity = activities[0]
            
            print("\nActivity fields available:")
            for key, value in first_activity.items():
                print(f"  - {key}: {type(value).__name__} = {str(value)[:50]}...")
                
            # Check linked_contacts structure
            if "linked_contacts" in first_activity:
                print("\nlinked_contacts structure:")
                print(f"  Type: {type(first_activity['linked_contacts'])}")
                if first_activity['linked_contacts']:
                    print(f"  First item: {first_activity['linked_contacts'][0]}")
        else:
            print("No activities found")
            
    except Exception as e:
        print(f"Redtail error: {e}")
    
    # Test Orion
    print("\n\n2. ORION API FIELD MAPPING")
    print("-"*40)
    
    try:
        orion = OrionService()
        
        # Try to search
        print("\nSearching Orion for 'Peters'...")
        clients = orion.search_clients(email="peters@example.com")
        
        if clients:
            print(f"Found {len(clients)} clients")
            
            first_client = clients[0]
            print("\nOrion client fields:")
            for key, value in first_client.items():
                print(f"  - {key}: {type(value).__name__} = {str(value)[:50]}...")
        else:
            print("No Orion clients found")
            
            # Show what endpoint we're hitting
            print(f"\nOrion base URL: {orion.base_url}")
            print(f"Session token configured: {'Yes' if orion.session_token else 'No'}")
            
    except Exception as e:
        print(f"Orion error: {e}")
    
    print("\n" + "="*80)
    print("FIELD MAPPING RECOMMENDATIONS")
    print("="*80)
    
    print("""
Based on the API responses above, here are the field mapping issues:

1. REDTAIL ISSUES:
   - Contact search returns basic fields only
   - Detailed contact endpoint may have different field names
   - Activities use 'linked_contacts' array, not 'contact_id'
   - Date formats may vary (check date_of_birth format)

2. ORION ISSUES:  
   - 404 errors suggest wrong endpoint or authentication
   - May need different search parameters
   - Client ID format might be different

3. RECOMMENDATIONS:
   - Map Redtail fields based on actual response structure
   - Use nested field access for complex objects
   - Handle multiple date formats
   - Add fallback logic for missing fields
""")

if __name__ == "__main__":
    analyze_field_mapping()
