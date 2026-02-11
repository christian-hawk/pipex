#!/usr/bin/env python3
"""
Test script to verify Redtail contact extraction with real API data.
This script tests that phone, email, and address are properly extracted.
"""

import sys
import os
import logging

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from services.redtail_service import RedtailService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_redtail_extraction():
    """Test Redtail contact extraction with real API data."""
    try:
        # Initialize Redtail service
        service = RedtailService()
        logger.info("✓ Redtail service initialized successfully")

        # Search for a contact (using Paula Bakovka as example from previous tests)
        email = "paula.bakovka@example.com"  # Replace with real test email
        logger.info(f"Searching for contact with email: {email}")

        contacts = service.search_contacts(email=email)
        if not contacts:
            logger.warning(f"No contacts found for email: {email}")
            logger.info("Searching for all recent contacts...")
            contacts = service.search_contacts()[:5]  # Get first 5 contacts

        if not contacts:
            logger.error("No contacts found in Redtail")
            return

        logger.info(f"✓ Found {len(contacts)} contact(s)")

        # Test extraction for first contact
        for i, contact in enumerate(contacts[:3]):  # Test first 3 contacts
            contact_id = contact.get("id")
            logger.info(f"\n{'='*60}")
            logger.info(f"Testing contact #{i+1}: ID={contact_id}")
            logger.info(f"{'='*60}")

            # Get detailed contact info
            detailed = service.get_contact(contact_id)

            # Test email extraction
            email = service._get_email_from_contact(detailed)
            logger.info(f"Email: {email or '(none)'}")

            # Test phone extraction
            phone = service._get_phone_from_contact(detailed)
            logger.info(f"Phone: {phone or '(none)'}")

            # Test address extraction
            address = service._get_address_from_contact(detailed)
            if address:
                logger.info(f"Address:")
                logger.info(f"  Street: {address.get('street') or '(none)'}")
                logger.info(f"  City: {address.get('city') or '(none)'}")
                logger.info(f"  State: {address.get('state') or '(none)'}")
                logger.info(f"  Zip: {address.get('zip') or '(none)'}")
            else:
                logger.info("Address: (none)")

            # Test full household extraction
            logger.info("\nTesting get_households_from_redtail()...")
            households = service.get_households_from_redtail(email=email)
            if households:
                household = households[0]
                logger.info("✓ Household data extracted successfully:")
                logger.info(f"  Name: {household.get('name')}")
                logger.info(f"  Email: {household.get('email')}")
                logger.info(f"  Phone: {household.get('phone')}")
                if household.get('address'):
                    addr = household['address']
                    logger.info(f"  Address: {addr.get('street')}, {addr.get('city')}, {addr.get('state')} {addr.get('zip')}")
            else:
                logger.warning("No household data returned")

        logger.info(f"\n{'='*60}")
        logger.info("✓ Redtail extraction test completed successfully!")
        logger.info(f"{'='*60}")

    except Exception as e:
        logger.error(f"✗ Test failed with error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    test_redtail_extraction()
