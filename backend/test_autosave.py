#!/usr/bin/env python3
"""Test script to verify auto-save functionality after merge."""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000/api/v1"
COMPASS_ID = "e8d29a4e-34b9-43db-95ac-26bfc38e66f5"

def test_field_updates():
    """Test updating various fields to verify auto-save functionality."""
    
    test_fields = [
        {
            "field": "client_name",
            "value": f"Test Client {datetime.now().strftime('%H:%M:%S')}"
        },
        {
            "field": "date_of_birth", 
            "value": "1980-01-01"
        },
        {
            "field": "meeting_attendees",
            "value": ["Alice", "Bob", "Charlie"]
        },
        {
            "field": "prepared_by",
            "value": ["Admin", "Assistant"]
        },
        {
            "field": "comfort_spectrum",
            "value": "yellow"
        },
        {
            "field": "evexia_accounting_client",
            "value": True
        },
        {
            "field": "permission_to_share",
            "value": False
        },
        {
            "field": "tax_notes",
            "value": "Updated tax notes with timestamp: " + datetime.now().isoformat()
        }
    ]
    
    print(f"Testing auto-save for compass {COMPASS_ID}\n")
    print("=" * 50)
    
    for test_data in test_fields:
        field = test_data["field"]
        value = test_data["value"]
        
        # Update single field
        update_data = {field: value}
        
        response = requests.patch(
            f"{BASE_URL}/compass/{COMPASS_ID}",
            json=update_data
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print(f"✓ Updated {field}: {value}")
            else:
                print(f"✗ Failed to update {field}: {result}")
        else:
            print(f"✗ HTTP {response.status_code} for {field}")
        
        # Small delay to simulate user typing
        time.sleep(0.5)
    
    print("\n" + "=" * 50)
    print("Verifying all fields were saved...")
    
    # Get the compass data to verify
    response = requests.get(f"{BASE_URL}/compass/{COMPASS_ID}")
    if response.status_code == 200:
        compass_data = response.json()
        
        print("\nCurrent compass data:")
        for field, value in test_data.items():
            if field in compass_data:
                print(f"  {field}: {compass_data[field]}")
    else:
        print(f"Failed to retrieve compass: HTTP {response.status_code}")

if __name__ == "__main__":
    test_field_updates()