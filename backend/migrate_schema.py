#!/usr/bin/env python3
"""One-time migration script to add new fields to Cloud SQL database."""

import os
import sys
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def run_migration():
    """Run schema migration to add new fields."""
    # Get database connection details from environment
    db_user = os.getenv("database_username", "evexia_user")
    db_password = os.getenv("database_password", "apppwd")
    db_name = "evexia"

    # For Cloud Run, use Unix socket connection
    unix_socket = "/cloudsql/evexia-wealth:us-central1:tai-evexia-db"

    try:
        # Connect to database
        conn = psycopg2.connect(
            dbname=db_name,
            user=db_user,
            password=db_password,
            host=unix_socket
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        print("Connected to database successfully")

        # Run migrations
        migrations = [
            "ALTER TABLE external_data.households ADD COLUMN IF NOT EXISTS client_since DATE;",
            "ALTER TABLE external_data.households ADD COLUMN IF NOT EXISTS referral_source VARCHAR;",
            "ALTER TABLE external_data.meetings ADD COLUMN IF NOT EXISTS meeting_series VARCHAR;",
            "ALTER TABLE external_data.meetings ADD COLUMN IF NOT EXISTS meeting_agenda TEXT;",
            "ALTER TABLE external_data.meetings ADD COLUMN IF NOT EXISTS meeting_location VARCHAR;",
        ]

        for migration in migrations:
            print(f"Executing: {migration}")
            cursor.execute(migration)
            print("  ✓ Success")

        # Verify
        cursor.execute("""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'external_data'
            AND table_name IN ('households', 'meetings')
            AND column_name IN ('client_since', 'referral_source', 'meeting_series', 'meeting_agenda', 'meeting_location')
            ORDER BY table_name, column_name;
        """)

        print("\nVerification - New columns:")
        for row in cursor.fetchall():
            print(f"  {row[0]}: {row[1]}")

        cursor.close()
        conn.close()

        print("\n✓ Migration completed successfully!")
        return 0

    except Exception as e:
        print(f"✗ Migration failed: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(run_migration())
