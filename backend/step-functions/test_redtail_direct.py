#!/usr/bin/env python3
"""
Direct test of Redtail API with real credentials
"""

import json
import base64
import requests
from datetime import datetime

# Redtail credentials from evexia-dagster
REDTAIL_API_KEY = "62888bde-f4db-49b4-92f4-f3c739e5f646"
REDTAIL_USERNAME = "TeammateAI"
REDTAIL_PASSWORD = "TeammateAI#2025"
REDTAIL_BASE_URL = "https://crm.redtailtechnology.com/api/public/v1"

def authenticate_redtail():
    """Authenticate with Redtail and get UserKey"""
    print("🔐 Authenticating with Redtail...")
    
    # Create Basic Auth credentials
    credentials = f"{REDTAIL_API_KEY}:{REDTAIL_USERNAME}:{REDTAIL_PASSWORD}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()
    
    auth_url = f"{REDTAIL_BASE_URL}/authentication"
    headers = {
        "Authorization": f"Basic {encoded_credentials}",
        "Content-Type": "application/json",
    }
    
    try:
        response = requests.get(auth_url, headers=headers, timeout=30)
        print(f"  Auth Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"  Auth Response: {json.dumps(data, indent=2)[:500]}...")
            
            # Try different ways to get UserKey
            user_key = None
            if "authenticated_user" in data:
                auth_user = data["authenticated_user"]
                user_key = auth_user.get("user_key") or auth_user.get("UserKey") or auth_user.get("userKey")
            
            if not user_key:
                user_key = data.get("UserKey") or data.get("user_key") or data.get("userkey")
            
            if user_key:
                print(f"✅ Authentication successful! UserKey: {user_key[:20]}...")
                return user_key
            else:
                print(f"⚠️ No UserKey found in response")
                print(f"  Full response keys: {list(data.keys())}")
                return None
        else:
            print(f"❌ Authentication failed: {response.status_code}")
            print(f"  Response: {response.text[:500]}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        return None

def search_contact_by_email(user_key, email):
    """Search for a contact by email"""
    print(f"\n🔍 Searching for contact with email: {email}")
    
    # Use Userkeyauth format with combined API key and UserKey
    auth_string = f"{REDTAIL_API_KEY}:{user_key}"
    encoded_auth = base64.b64encode(auth_string.encode()).decode()
    
    headers = {
        "Authorization": f"Userkeyauth {encoded_auth}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    # Try search endpoint
    search_url = f"{REDTAIL_BASE_URL}/contacts/search"
    params = {"email": email}
    
    try:
        response = requests.get(search_url, headers=headers, params=params, timeout=30)
        print(f"  Search Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            contacts = data.get("contacts", [])
            
            if contacts:
                contact = contacts[0]
                print(f"✅ Found contact: {contact.get('first_name')} {contact.get('last_name')}")
                print(f"  Contact ID: {contact.get('id')}")
                return contact.get("id")
            else:
                print(f"⚠️ No contacts found with email: {email}")
                return None
        else:
            print(f"❌ Search failed: {response.status_code}")
            print(f"  Response: {response.text[:500]}")
            return None
            
    except Exception as e:
        print(f"❌ Search error: {e}")
        return None

def get_contact_details(user_key, contact_id):
    """Get full contact details"""
    print(f"\n📋 Getting contact details for ID: {contact_id}")
    
    # Use Userkeyauth format with combined API key and UserKey
    auth_string = f"{REDTAIL_API_KEY}:{user_key}"
    encoded_auth = base64.b64encode(auth_string.encode()).decode()
    
    headers = {
        "Authorization": f"Userkeyauth {encoded_auth}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    contact_url = f"{REDTAIL_BASE_URL}/contacts/{contact_id}"
    
    try:
        response = requests.get(contact_url, headers=headers, timeout=30)
        print(f"  Contact Response Status: {response.status_code}")
        
        if response.status_code == 200:
            contact = response.json()
            
            # Extract key fields
            print(f"\n✅ Contact Details Retrieved:")
            print(f"  Name: {contact.get('first_name', '')} {contact.get('last_name', '')}")
            print(f"  Email: {contact.get('emails', [{}])[0].get('address') if contact.get('emails') else 'N/A'}")
            print(f"  Phone: {contact.get('phones', [{}])[0].get('number') if contact.get('phones') else 'N/A'}")
            print(f"  DOB: {contact.get('date_of_birth', 'N/A')}")
            print(f"  Category: {contact.get('category', 'N/A')}")
            print(f"  Status: {contact.get('status', {}).get('name', 'N/A')}")
            
            # Count available fields
            available_fields = sum(1 for v in contact.values() if v)
            print(f"\n  Total fields with data: {available_fields}")
            
            return contact
        else:
            print(f"❌ Failed to get contact: {response.status_code}")
            print(f"  Response: {response.text[:500]}")
            return None
            
    except Exception as e:
        print(f"❌ Error getting contact: {e}")
        return None

def get_contact_udfs(user_key, contact_id):
    """Get User Defined Fields for contact"""
    print(f"\n🔧 Getting UDFs for contact ID: {contact_id}")
    
    # Use Userkeyauth format with combined API key and UserKey
    auth_string = f"{REDTAIL_API_KEY}:{user_key}"
    encoded_auth = base64.b64encode(auth_string.encode()).decode()
    
    headers = {
        "Authorization": f"Userkeyauth {encoded_auth}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    udf_url = f"{REDTAIL_BASE_URL}/contacts/{contact_id}/udf"
    
    try:
        response = requests.get(udf_url, headers=headers, timeout=30)
        print(f"  UDF Response Status: {response.status_code}")
        
        if response.status_code == 200:
            udfs = response.json()
            
            if udfs:
                print(f"✅ UDFs Retrieved:")
                for key, value in list(udfs.items())[:5]:  # Show first 5
                    if value:
                        print(f"  {key}: {value}")
            else:
                print(f"⚠️ No UDFs found")
            
            return udfs
        else:
            print(f"⚠️ UDF request returned: {response.status_code}")
            return {}
            
    except Exception as e:
        print(f"⚠️ Error getting UDFs: {e}")
        return {}

def test_redtail_connection():
    """Main test function"""
    print("🚀 Testing Redtail API Connection")
    print("=" * 50)
    
    # Step 1: Authenticate
    user_key = authenticate_redtail()
    if not user_key:
        print("\n❌ Authentication failed. Please check credentials.")
        return False
    
    # Step 2: Search for Garry Peters
    test_email = "garry.peters@outlook.com"
    contact_id = search_contact_by_email(user_key, test_email)
    
    # If not found, try to list contacts
    if not contact_id:
        print("\n📋 Trying to list all contacts...")
        auth_string = f"{REDTAIL_API_KEY}:{user_key}"
        encoded_auth = base64.b64encode(auth_string.encode()).decode()
        
        headers = {
            "Authorization": f"Userkeyauth {encoded_auth}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        list_url = f"{REDTAIL_BASE_URL}/contacts"
        response = requests.get(list_url, headers=headers, params={"count": 5}, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            contacts = data.get("contacts", [])
            print(f"  Found {len(contacts)} contacts")
            
            for contact in contacts[:3]:
                print(f"  - {contact.get('first_name')} {contact.get('last_name')} ({contact.get('id')})")
            
            if contacts:
                # Use first contact for testing
                contact_id = contacts[0].get("id")
                print(f"\n  Using first contact for testing: {contact_id}")
    
    # Step 3: Get contact details
    if contact_id:
        contact = get_contact_details(user_key, contact_id)
        
        if contact:
            # Step 4: Get UDFs
            udfs = get_contact_udfs(user_key, contact_id)
            
            # Save full data
            full_data = {
                "contact": contact,
                "udfs": udfs,
                "extraction_timestamp": datetime.utcnow().isoformat()
            }
            
            with open('/tmp/redtail_test_data.json', 'w') as f:
                json.dump(full_data, f, indent=2)
            
            print(f"\n💾 Full data saved to /tmp/redtail_test_data.json")
            print(f"\n✅ Redtail API test successful!")
            return True
    
    print(f"\n⚠️ Test completed with warnings")
    return False

if __name__ == "__main__":
    success = test_redtail_connection()
    
    if success:
        print("\n🎉 Ready to use Redtail data in Step Functions!")
    else:
        print("\n⚠️ Check the output above for issues")