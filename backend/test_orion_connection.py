#!/usr/bin/env python3
"""
Orion API Connection Test
Tests Orion API and shows what account type data is available
"""

import os
import sys
import json
import base64
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from services.orion_service import OrionService


def decode_jwt_token(token):
    """Decode JWT token to check expiration"""
    try:
        parts = token.split('.')
        if len(parts) < 2:
            return None

        payload = parts[1]
        # Add padding
        padding = 4 - len(payload) % 4
        if padding != 4:
            payload += '=' * padding

        decoded = base64.urlsafe_b64decode(payload)
        return json.loads(decoded)
    except Exception as e:
        print(f"⚠️  Could not decode token: {e}")
        return None


def print_separator(char="=", length=80):
    print(char * length)


def main():
    print_separator()
    print("ORION API CONNECTION TEST")
    print_separator()
    print()

    # Initialize Orion service
    print("📋 Step 1: Loading Orion configuration...")
    orion = OrionService()

    if not orion.session_token:
        print("❌ ERROR: No Orion token found!")
        print("\nPlease ensure .env.orion file exists with:")
        print("API_TOKEN=your_token_here")
        return False

    print(f"✅ Token loaded")
    print(f"   Base URL: {orion.base_url}")
    print(f"   Token preview: {orion.session_token[:50]}...")
    print()

    # Check token expiration
    print("📋 Step 2: Validating token...")
    token_data = decode_jwt_token(orion.session_token)
    if token_data and 'exp' in token_data:
        exp_timestamp = token_data['exp']
        exp_date = datetime.fromtimestamp(exp_timestamp)
        now = datetime.now()

        print(f"   Expiration: {exp_date}")
        print(f"   Current:    {now}")

        if now > exp_date:
            print(f"   Status: ⚠️  EXPIRED ({(now - exp_date).days} days ago)")
            print("\n❌ Token is expired! Please get a fresh token from Orion.")
            return False
        else:
            time_left = exp_date - now
            print(f"   Status: ✅ VALID (expires in {time_left.days} days)")
    print()

    # Test connection
    print("📋 Step 3: Testing API connection...")
    print_separator("-")
    connected = orion.test_connection()

    if not connected:
        print("❌ Connection test FAILED")
        print("\nPossible issues:")
        print("  - Token is invalid or expired")
        print("  - Base URL is incorrect")
        print("  - Network connectivity issues")
        return False

    print("✅ Connection test PASSED")
    print()

    # Get households
    print("📋 Step 4: Fetching households...")
    print_separator("-")
    try:
        households = orion.get_households()

        if not households:
            print("⚠️  No households found")
            return True

        print(f"✅ Found {len(households)} household(s)")

        # Show first household
        household = households[0]
        household_id = household.get('id')
        print(f"\nFirst Household:")
        print(f"  ID: {household_id}")
        print(f"  Name: {household.get('name', 'N/A')}")
        print()

        # Get accounts for this household
        if household_id:
            print("📋 Step 5: Fetching accounts...")
            print_separator("-")

            accounts = orion.get_household_accounts(household_id)

            if not accounts:
                print("⚠️  No accounts found for this household")
                return True

            print(f"✅ Found {len(accounts)} account(s)")
            print()

            # Display first account in detail
            print("📋 Step 6: Analyzing account data structure...")
            print_separator("-")
            print("\n🔍 FIRST ACCOUNT - FULL DETAILS:")
            print_separator("=")

            account = accounts[0]
            print(json.dumps(account, indent=2, default=str))

            # Extract and highlight important fields
            print()
            print_separator("=")
            print("🎯 KEY FIELDS FOR ACCOUNT TYPE DETECTION:")
            print_separator("=")

            important_fields = [
                'accountType', 'accountTypeDescription', 'accountTypeName',
                'registrationType', 'registration', 'registrationName',
                'taxStatus', 'taxStatusName', 'taxable',
                'classification', 'category', 'accountCategory',
                'type', 'typeName', 'typeDescription',
                'qualified', 'isQualified', 'isTaxDeferred'
            ]

            found_fields = {}

            # Check top-level fields
            for field in important_fields:
                if field in account:
                    found_fields[field] = account[field]

            # Check nested objects
            for key, value in account.items():
                if isinstance(value, dict):
                    for nested_field in important_fields:
                        if nested_field in value:
                            found_fields[f"{key}.{nested_field}"] = value[nested_field]

            if found_fields:
                print("\n✅ Found relevant fields:")
                for field, value in found_fields.items():
                    print(f"  • {field}: {value}")
            else:
                print("\n⚠️  No obvious account type fields found")
                print("   (Check full JSON above for other possibilities)")

            # Summary
            print()
            print_separator("=")
            print("📊 SUMMARY:")
            print_separator("=")
            print(f"✅ API Connection: Working")
            print(f"✅ Households: {len(households)} found")
            print(f"✅ Accounts: {len(accounts)} found")
            print(f"✅ Account Type Fields: {len(found_fields)} found")

            if found_fields:
                print("\n💡 Recommendation:")
                print("   Use these fields to determine account type (IRA, Roth, 401k, etc.)")
                print("   and qualified vs non-qualified status.")
            else:
                print("\n⚠️  Warning:")
                print("   No standard account type fields found in Orion response.")
                print("   May need to infer from account name or use alternate approach.")

            return True

    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print()
    success = main()
    print()
    print_separator()

    if success:
        print("✅ TEST COMPLETED SUCCESSFULLY")
    else:
        print("❌ TEST FAILED")

    print_separator()
    print()

    sys.exit(0 if success else 1)
