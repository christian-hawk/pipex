"""Admin endpoints for database management."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from src.db.session import get_db

router = APIRouter()


@router.post("/migrate")
def run_migration(db: Session = Depends(get_db)):
    """Run schema migration to add new fields.

    This is a one-time migration endpoint that can be removed after deployment.
    """
    try:
        migrations = [
            "ALTER TABLE external_data.households ADD COLUMN IF NOT EXISTS client_since DATE;",
            "ALTER TABLE external_data.households ADD COLUMN IF NOT EXISTS referral_source VARCHAR;",
            "ALTER TABLE external_data.meetings ADD COLUMN IF NOT EXISTS meeting_series VARCHAR;",
            "ALTER TABLE external_data.meetings ADD COLUMN IF NOT EXISTS meeting_agenda TEXT;",
            "ALTER TABLE external_data.meetings ADD COLUMN IF NOT EXISTS meeting_location VARCHAR;",
        ]

        results = []
        for migration in migrations:
            db.execute(text(migration))
            results.append({"sql": migration, "status": "success"})

        db.commit()

        # Verify
        verify_query = text("""
            SELECT table_name, column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'external_data'
            AND table_name IN ('households', 'meetings')
            AND column_name IN ('client_since', 'referral_source', 'meeting_series', 'meeting_agenda', 'meeting_location')
            ORDER BY table_name, column_name;
        """)

        verification = []
        for row in db.execute(verify_query):
            verification.append({
                "table": row[0],
                "column": row[1],
                "type": row[2]
            })

        return {
            "status": "success",
            "migrations": results,
            "verification": verification
        }

    except Exception as e:
        db.rollback()
        return {
            "status": "error",
            "error": str(e)
        }
