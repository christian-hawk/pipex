#!/usr/bin/env python3
"""
Create test data in the database for testing compass creation.
This creates a meeting with household and person data based on Redtail activity 108722.
"""

import sys
import os
from datetime import datetime
from uuid import uuid4

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from db.session import SessionLocal
from db.models.external_data.households import Household
from db.models.external_data.persons import Person
from db.models.external_data.meetings import Meeting
from db.models.external_data.household_members import HouseholdMember


def create_test_data():
    """Create test data for activity 108722 (Paula Bakovka)."""

    db = SessionLocal()

    try:
        print(f"\n{'='*60}")
        print(f"Creating Test Data for Activity 108722")
        print(f"{'='*60}\n")

        # Check if meeting already exists
        existing_meeting = db.query(Meeting).filter(
            Meeting.meeting_id == "108722"
        ).first()

        if existing_meeting:
            print("✓ Meeting 108722 already exists in database")
            print(f"  Household ID: {existing_meeting.household_id}")
            print(f"  Meeting Date: {existing_meeting.meeting_date}")
            return

        # 1. Create household for Paula Bakovka
        print("Step 1: Creating household...")
        household_id = uuid4()
        household = Household(
            id=household_id,
            redtail_id="17452",  # Paula Bakovka's contact ID from Redtail
            name="Paula Bakovka",
            # Contact info - Redtail doesn't have this data, so using placeholders
            primary_email="paula.bakovka@example.com",
            primary_phone="(555) 123-4567",
            address_street="123 Main Street",
            address_city="Springfield",
            address_state="IL",
            address_zip="62701"
        )
        db.add(household)
        print(f"✓ Household created: {household_id}")

        # 2. Create person for Paula Bakovka
        print("\nStep 2: Creating person...")
        person_id = uuid4()
        person = Person(
            id=person_id,
            redtail_id="17452",
            first_name="Paula",
            last_name="Bakovka",
            date_of_birth=datetime(1970, 1, 1).date(),  # Placeholder
            email="paula.bakovka@example.com",
            phone="(555) 123-4567"
        )
        db.add(person)
        print(f"✓ Person created: {person_id}")

        # 3. Link person to household
        print("\nStep 3: Linking person to household...")
        household_member = HouseholdMember(
            household_id=household_id,
            person_id=person_id,
            client_index=1,
            role="primary"
        )
        db.add(household_member)
        print(f"✓ Household member link created")

        # 4. Create meeting for activity 108722
        print("\nStep 4: Creating meeting...")
        meeting = Meeting(
            meeting_id="108722",  # Use activity ID as meeting ID
            household_id=household_id,
            meeting_date=datetime(2026, 3, 4, 0, 0, 0),  # From Redtail: 2026-03-03T23:00:00.000Z (adjusted for timezone)
            subject="Annual Review with Jessica",
            team_notes="Test meeting created for compass testing"
        )
        db.add(meeting)
        print(f"✓ Meeting created: 108722")

        # 5. Commit all changes
        db.commit()

        print(f"\n{'='*60}")
        print(f"✓ SUCCESS: Test data created")
        print(f"{'='*60}")
        print(f"\nDatabase IDs:")
        print(f"  Household: {household_id}")
        print(f"  Person: {person_id}")
        print(f"  Meeting: 108722")
        print(f"\nYou can now create a compass:")
        print(f'  curl -X POST http://localhost:8000/api/v1/compass \\')
        print(f'    -H "Content-Type: application/json" \\')
        print(f'    -d \'{{\"activityId\": \"108722\"}}\'')
        print()

    except Exception as e:
        print(f"\nERROR: Failed to create test data: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    create_test_data()
