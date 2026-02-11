#!/usr/bin/env python3
"""Test script to fetch Paula's UDF fields and Orion data"""

import os
import sys
import json

# Add backend to path
sys.path.insert(0, '/Users/christophercampbell/Desktop/lemonade-stand/evexia-wealth/develop/tai-evexia-gcp-demo/backend')

from src.services.redtail_service import get_redtail_service
from src.services.orion_service import get_orion_service

def test_paula():
    print("=" * 60)
    print("Testing Paula Bakovka - Contact ID: 17452")
    print("=" * 60)
    
    # Initialize services
    print("\n1. Initializing Redtail service...")
    try:
        redtail = get_redtail_service()
        print("   ✓ Redtail authenticated successfully")
    except Exception as e:
        print(f"   ✗ Failed to authenticate with Redtail: {e}")
        return
    
    print("\n2. Initializing Orion service...")
    try:
        orion = get_orion_service()
        print("   ✓ Orion service initialized")
    except Exception as e:
        print(f"   ✗ Failed to initialize Orion: {e}")
        return
    
    # Get contact info
    print("\n3. Fetching Paula's contact info...")
    try:
        contact = redtail.get_contact("17452")
        if contact:
            print(f"   ✓ Contact found: {contact.get('first_name')} {contact.get('last_name')}")
            print(f"   Email: {contact.get('email')}")
        else:
            print("   ✗ Contact not found")
            return
    except Exception as e:
        print(f"   ✗ Failed to get contact: {e}")
        return
    
    # Get UDF fields
    print("\n4. Fetching UDF fields...")
    try:
        udfs = redtail.get_contact_udfs("17452")
        print(f"   ✓ Found {len(udfs)} UDF fields")
        
        if udfs:
            print("\n   UDF Fields:")
            for udf in udfs:
                field_name = udf.get("contact_udf_field_name") or udf.get("field_name") or udf.get("name")
                field_value = udf.get("field_value") or udf.get("value")
                if field_name and field_value:
                    print(f"     - {field_name}: {field_value}")
        else:
            print("   No UDF fields found")
    except Exception as e:
        print(f"   ✗ Failed to get UDFs: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Get Orion Key
    print("\n5. Extracting Orion Key from UDFs...")
    try:
        orion_key = redtail.get_orion_key_from_contact("17452")
        if orion_key:
            print(f"   ✓ Orion Key found: {orion_key}")
        else:
            print("   ✗ No Orion Key found in UDF fields")
            print("   (Looking for field named 'Orion Key')")
            return
    except Exception as e:
        print(f"   ✗ Failed to extract Orion Key: {e}")
        return
    
    # Fetch AUM from Orion
    print(f"\n6. Fetching AUM from Orion for client {orion_key}...")
    try:
        aum = orion.get_client_aum_by_id(orion_key)
        print(f"   ✓ Total AUM: ${aum:,.2f}")
        
        # Also get account details
        print(f"\n7. Fetching account details...")
        accounts = orion.get_client_accounts(orion_key)
        if accounts:
            print(f"   ✓ Found {len(accounts)} accounts:")
            for acc in accounts:
                acc_name = acc.get('name', 'Unknown')
                acc_value = acc.get('marketValue', acc.get('value', 0))
                print(f"     - {acc_name}: ${acc_value:,.2f}")
        else:
            print("   No accounts found")
            
    except Exception as e:
        print(f"   ✗ Failed to get AUM from Orion: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)

if __name__ == "__main__":
    test_paula()
