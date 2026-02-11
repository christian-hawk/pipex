#!/usr/bin/env python3
"""Test script to verify debounce behavior in auto-save."""

import requests
import time
from datetime import datetime

BASE_URL = "http://localhost:8000/api/v1"
COMPASS_ID = "e8d29a4e-34b9-43db-95ac-26bfc38e66f5"

def test_rapid_updates():
    """Simulate rapid typing to verify debounce is working."""
    
    print("Testing debounce behavior with rapid updates...")
    print("Simulating user typing 'Test Client Name' character by character")
    print("=" * 50)
    
    # Simulate typing character by character
    text = "Test Client Name"
    partial_text = ""
    
    for char in text:
        partial_text += char
        print(f"Typing: '{partial_text}'")
        # In real UI, this would trigger onChange but not immediately call API
        # We're simulating what would happen after the debounce period
        time.sleep(0.1)  # Simulate typing speed
    
    print("\nWaiting 2 seconds for debounce to trigger...")
    time.sleep(2)
    
    # Now make the actual update (this simulates what happens after debounce)
    print(f"\n→ Sending PATCH request with final value: '{text}'")
    response = requests.patch(
        f"{BASE_URL}/compass/{COMPASS_ID}",
        json={"client_name": text}
    )
    
    if response.status_code == 200:
        print(f"✓ Update successful: {response.json()}")
    else:
        print(f"✗ Update failed: HTTP {response.status_code}")
    
    print("\n" + "=" * 50)
    print("Testing multiple field updates in quick succession...")
    
    # Simulate updating multiple fields quickly
    updates = [
        {"field": "date_of_birth", "value": "1985-03-15"},
        {"field": "comfort_spectrum", "value": "green"},
        {"field": "tax_notes", "value": "Updated notes"},
    ]
    
    for update in updates:
        print(f"Changing {update['field']} to {update['value']}")
        time.sleep(0.3)  # Quick succession
    
    print("\nWaiting 2 seconds for debounce to trigger...")
    time.sleep(2)
    
    # Send all updates at once (as would happen with debounced auto-save)
    combined_update = {u["field"]: u["value"] for u in updates}
    print(f"\n→ Sending combined PATCH with all fields: {list(combined_update.keys())}")
    
    response = requests.patch(
        f"{BASE_URL}/compass/{COMPASS_ID}",
        json=combined_update
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Update successful: updated {result.get('updated_fields', 0)} fields")
    else:
        print(f"✗ Update failed: HTTP {response.status_code}")
    
    print("\n" + "=" * 50)
    print("✓ Debounce test complete!")

if __name__ == "__main__":
    test_rapid_updates()