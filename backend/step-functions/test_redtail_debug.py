#!/usr/bin/env python3
"""
Debug test of Redtail Lambda to find the issue
"""

import sys
import os
import json
from datetime import datetime

# Add the functions directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'functions', 'extract_redtail'))

# Set environment variables
os.environ['REDTAIL_API_KEY'] = '62888bde-f4db-49b4-92f4-f3c739e5f646'
os.environ['REDTAIL_USERNAME'] = 'TeammateAI'
os.environ['REDTAIL_PASSWORD'] = 'TeammateAI#2025'
os.environ['USE_MOCK_DATA'] = 'false'
os.environ['LOG_LEVEL'] = 'DEBUG'

def debug_redtail():
    """Debug Redtail extraction step by step"""
    print("🔍 Debugging Redtail Extraction")
    print("=" * 50)
    
    from handler import RedtailExtractor
    
    # Create extractor
    credentials = {
        'api_key': os.environ['REDTAIL_API_KEY'],
        'username': os.environ['REDTAIL_USERNAME'],
        'password': os.environ['REDTAIL_PASSWORD']
    }
    
    extractor = RedtailExtractor(credentials)
    
    # Step 1: Authenticate
    print("\n1️⃣ Authenticating...")
    user_key = extractor.authenticate()
    print(f"   UserKey: {user_key[:20]}...")
    
    # Step 2: Get contact
    contact_id = "9214"
    print(f"\n2️⃣ Getting contact {contact_id}...")
    contact = extractor.get_contact(contact_id)
    print(f"   Contact type: {type(contact)}")
    print(f"   Contact keys: {list(contact.keys())[:10]}")
    print(f"   Type field: {contact.get('type')}")
    print(f"   Company name: {contact.get('company_name')}")
    print(f"   Full name: {contact.get('full_name')}")
    print(f"   Status: {contact.get('status')}")
    
    # Check status field structure
    if 'status' in contact:
        status = contact['status']
        print(f"\n   Status type: {type(status)}")
        if isinstance(status, dict):
            print(f"   Status keys: {list(status.keys())}")
            print(f"   Status name: {status.get('name')}")
        else:
            print(f"   Status value: {status}")
    
    # Step 3: Get UDFs (optional)
    print(f"\n3️⃣ Getting UDFs...")
    udfs = extractor.get_contact_udfs(contact_id)
    print(f"   UDFs: {udfs}")
    
    # Step 4: Test extraction
    print(f"\n4️⃣ Testing full extraction...")
    try:
        result = extractor.extract_all_fields(contact_id)
        print(f"   ✅ Extraction successful")
        print(f"   Mapped fields: {list(result['mapped_fields'].keys())[:5]}")
    except Exception as e:
        print(f"   ❌ Extraction failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_redtail()