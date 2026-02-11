#!/usr/bin/env python3
"""Debug script to check what's in compass storage"""

import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def check_compass_data(compass_id):
    """Check what data is stored for a compass"""
    
    print(f"\n📋 Checking compass: {compass_id}\n")
    
    response = requests.get(f"{BASE_URL}/compass/{compass_id}")
    
    if response.status_code == 200:
        data = response.json()
        
        print("Stored data keys:")
        for key in data.keys():
            value = data[key]
            if isinstance(value, dict):
                print(f"  {key}: <dict with {len(value)} keys>")
            elif isinstance(value, list):
                print(f"  {key}: <list with {len(value)} items>")
            elif isinstance(value, str) and len(value) > 50:
                print(f"  {key}: {value[:50]}...")
            else:
                print(f"  {key}: {value}")
        
        print("\n🔍 Checking specific fields:")
        fields_to_check = [
            'client_name', 
            'date_of_birth', 
            'last_meeting',
            'comfort_spectrum',
            'explanation',
            'notes',
            'field',  # Check if erroneous field/value pairs exist
            'value'
        ]
        
        for field in fields_to_check:
            if field in data:
                print(f"  ✅ {field}: {data[field]}")
            else:
                print(f"  ❌ {field}: NOT FOUND")
        
        print("\n📄 Full data:")
        print(json.dumps(data, indent=2, default=str))
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    # The compass ID from your logs
    compass_id = "434f0b2f-d7a2-4ff1-8649-f734cb45f106"
    check_compass_data(compass_id)