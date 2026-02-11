#!/usr/bin/env python3
"""Test script to verify compass data persistence"""

import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_compass_save_and_load():
    # Create a compass
    compass_id = "test-compass-123"
    
    # Save some data
    print("\n1. Saving field data...")
    update_data = {
        "field": "client_name",
        "value": "John Doe Test"
    }
    
    response = requests.patch(f"{BASE_URL}/compass/{compass_id}", json=update_data)
    print(f"   Save response: {response.status_code}")
    print(f"   Response data: {response.json()}")
    
    # Save another field
    print("\n2. Saving another field...")
    update_data = {
        "field": "date_of_birth", 
        "value": "1980-01-01"
    }
    
    response = requests.patch(f"{BASE_URL}/compass/{compass_id}", json=update_data)
    print(f"   Save response: {response.status_code}")
    
    # Now retrieve the data
    print("\n3. Retrieving saved data...")
    response = requests.get(f"{BASE_URL}/compass/{compass_id}")
    saved_data = response.json()
    print(f"   Retrieved data keys: {list(saved_data.keys())}")
    
    # Check for our fields
    if "client_name" in saved_data:
        print(f"   ✅ client_name: {saved_data['client_name']}")
    else:
        print(f"   ❌ client_name not found!")
        
    if "date_of_birth" in saved_data:
        print(f"   ✅ date_of_birth: {saved_data['date_of_birth']}")
    else:
        print(f"   ❌ date_of_birth not found!")
    
    # Test full data update
    print("\n4. Testing full data update...")
    full_data = {
        "client_name": "Jane Smith Full",
        "date_of_birth": "1975-05-15",
        "last_meeting": "2026-01-15",
        "household": {
            "clients": [
                {"firstName": "Jane", "lastName": "Smith"}
            ]
        }
    }
    
    response = requests.patch(f"{BASE_URL}/compass/{compass_id}", json=full_data)
    print(f"   Save response: {response.status_code}")
    
    # Retrieve again
    print("\n5. Retrieving after full update...")
    response = requests.get(f"{BASE_URL}/compass/{compass_id}")
    saved_data = response.json()
    print(f"   Retrieved data keys: {list(saved_data.keys())}")
    
    if "client_name" in saved_data:
        print(f"   ✅ client_name: {saved_data['client_name']}")
    if "household" in saved_data:
        print(f"   ✅ household found with {len(saved_data['household'].get('clients', []))} clients")
    
    print("\n✅ Test complete!")
    print(f"\nFull saved data:\n{json.dumps(saved_data, indent=2)}")

if __name__ == "__main__":
    test_compass_save_and_load()