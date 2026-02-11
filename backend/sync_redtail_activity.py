#!/usr/bin/env python3
"""
Script to manually sync a Redtail activity and its associated data into the database.
This is useful for testing the complete data flow: Redtail -> Database -> Compass -> Excel.
"""

import sys
import os
from datetime import datetime

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from db.session import SessionLocal
from services.redtail_service import RedtailService
from services.entity_resolver import resolve_household, resolve_person_from_redtail, resolve_meeting
from sqlalchemy.orm import Session


def sync_activity(activity_id: str):
    """Sync a Redtail activity and its associated household/person data into the database."""

    db = SessionLocal()
    redtail = RedtailService()

    try:
        print(f"\n{'='*60}")
        print(f"Syncing Redtail Activity: {activity_id}")
        print(f"{'='*60}\n")

        # 1. Get activity from Redtail
        print("Step 1: Fetching activity from Redtail...")
        activity_response = redtail.get_activity(activity_id)

        if not activity_response:
            print(f"ERROR: Activity {activity_id} not found in Redtail")
            return

        print(f"✓ Found activity: {activity_response.get('subject')}")
        print(f"  Date: {activity_response.get('start_date')}")
        print(f"  Linked contacts: {len(activity_response.get('linked_contacts', []))}")

        # 2. Process linked contacts (households/persons)
        linked_contacts = activity_response.get('linked_contacts', [])
        if not linked_contacts:
            print("WARNING: No linked contacts found for this activity")
            return

        # Use first linked contact as primary
        primary_contact = linked_contacts[0]
        contact_id = str(primary_contact['contact_id'])
        contact_name = primary_contact.get('full_name', 'Unknown')

        print(f"\nStep 2: Fetching contact details for {contact_name} (ID: {contact_id})...")
        contact_details = redtail.get_contact(contact_id)

        # Extract contact information using our helper methods
        email = redtail._get_email_from_contact(contact_details)
        phone = redtail._get_phone_from_contact(contact_details)
        address = redtail._get_address_from_contact(contact_details)

        print(f"✓ Contact details:")
        print(f"  Email: {email or '(none)'}")
        print(f"  Phone: {phone or '(none)'}")
        if address:
            print(f"  Address: {address.get('street')}, {address.get('city')}, {address.get('state')} {address.get('zip')}")
        else:
            print(f"  Address: (none)")

        # 3. Resolve/create household in database
        print(f"\nStep 3: Creating/updating household in database...")
        household = resolve_household(
            db=db,
            redtail_contact_id=contact_id,
            household_name=contact_name,
            phone=phone,
            email=email,
            address=address
        )
        print(f"✓ Household resolved: {household.id}")

        # 4. Resolve/create person in database
        print(f"\nStep 4: Creating/updating person in database...")
        first_name = contact_details.get('first_name', '')
        last_name = contact_details.get('last_name', '')

        person = resolve_person(
            db=db,
            redtail_contact_id=contact_id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            household_id=household.id
        )
        print(f"✓ Person resolved: {first_name} {last_name} (ID: {person.id})")

        # 5. Resolve/create meeting in database
        print(f"\nStep 5: Creating/updating meeting in database...")

        # Parse meeting date
        start_date_str = activity_response.get('start_date')
        if start_date_str:
            # Handle ISO format with milliseconds and Z
            if '.' in start_date_str:
                start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))
            else:
                start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))
        else:
            start_date = datetime.now()

        meeting = resolve_meeting(
            db=db,
            redtail_activity_id=activity_id,
            household_id=household.id,
            meeting_date=start_date,
            subject=activity_response.get('subject', 'Meeting'),
            notes=activity_response.get('notes')
        )
        print(f"✓ Meeting resolved: {meeting.id}")

        # 6. Commit all changes
        db.commit()

        print(f"\n{'='*60}")
        print(f"✓ SUCCESS: Activity {activity_id} synced to database")
        print(f"{'='*60}")
        print(f"\nDatabase IDs:")
        print(f"  Household: {household.id}")
        print(f"  Person: {person.id}")
        print(f"  Meeting: {meeting.id}")
        print(f"\nYou can now create a compass for this activity:")
        print(f"  curl -X POST http://localhost:8000/api/v1/compass \\")
        print(f"    -H 'Content-Type: application/json' \\")
        print(f"    -d '{{\"activityId\": \"{activity_id}\"}}'")
        print()

    except Exception as e:
        print(f"\nERROR: Failed to sync activity: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python sync_redtail_activity.py <activity_id>")
        print("Example: python sync_redtail_activity.py 108722")
        sys.exit(1)

    activity_id = sys.argv[1]
    sync_activity(activity_id)
