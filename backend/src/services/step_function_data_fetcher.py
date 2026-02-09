"""DataFetcherService implementation that runs the Step Functions Lambda pipeline.

Implements the DataFetcherService Protocol defined in data_fetcher.py.
Extracts data from Redtail + Orion via Lambda handlers, persists to PostgreSQL.
"""

import asyncio
import logging
import os
import sys
from uuid import UUID

from sqlalchemy.orm import Session

from src.db.models.external_data.meetings import Meeting
from src.schemas.compass import DataFetchResult
from src.services.entity_resolver import persist_extraction_results

logger = logging.getLogger(__name__)

# Ensure Lambda handler paths are importable
BACKEND_PATH = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STEP_FUNCTIONS_PATH = os.path.join(BACKEND_PATH, "step-functions")
if STEP_FUNCTIONS_PATH not in sys.path:
    sys.path.insert(0, STEP_FUNCTIONS_PATH)

os.environ.setdefault('USE_MOCK_DATA', 'false')
os.environ.setdefault('LOG_LEVEL', 'INFO')


class _MockContext:
    """Minimal mock of AWS Lambda context."""
    def __init__(self):
        import uuid as _uuid
        self.aws_request_id = f"local-{_uuid.uuid4().hex[:8]}"


class StepFunctionDataFetcher:
    """Runs the extraction pipeline and persists results for a meeting activity.

    Usage::

        fetcher = StepFunctionDataFetcher(db)
        result = await fetcher.fetch_data_for_activity(activity_id)
    """

    def __init__(self, db: Session, skip_orion: bool = True) -> None:
        self.db = db
        self.skip_orion = skip_orion

    async def fetch_data_for_activity(self, activity_id: UUID) -> DataFetchResult:
        """Run the full extraction pipeline for a meeting activity.

        1. Look up the meeting to get the household and client info
        2. Run Redtail + Orion extractors in parallel
        3. Consolidate results
        4. Calculate RMD
        5. Persist to PostgreSQL via entity_resolver
        """
        try:
            # Look up the meeting
            meeting = self.db.query(Meeting).filter(Meeting.meeting_id == activity_id).first()
            if meeting is None:
                return DataFetchResult(
                    status="failed",
                    activity_id=activity_id,
                    errors=[f"Meeting {activity_id} not found"],
                )

            # Import Lambda handlers
            from functions.extract_redtail.handler import lambda_handler as redtail_handler
            from functions.extract_orion.handler import lambda_handler as orion_handler
            from functions.consolidate_data.handler import lambda_handler as consolidate_handler
            from functions.calculate_rmd.handler import lambda_handler as rmd_handler

            context = _MockContext()

            # Parallel extraction
            redtail_event = {"client_id": meeting.external_event_id}
            orion_event = {"orion_key": meeting.external_event_id, "skip_orion": self.skip_orion}

            redtail_result, orion_result = await asyncio.gather(
                asyncio.to_thread(redtail_handler, redtail_event, context),
                asyncio.to_thread(orion_handler, orion_event, context),
            )

            # Consolidate
            consolidation_result = await asyncio.to_thread(
                consolidate_handler,
                {
                    "extractionResults": [
                        {"redtail": redtail_result},
                        {"orion": orion_result},
                    ],
                    "meeting_id": str(activity_id),
                    "trigger_type": "data_fetcher",
                },
                context,
            )

            consolidated_data = consolidation_result.get("consolidatedData", {})

            # RMD
            rmd_result = None
            if consolidated_data.get("portfolio", {}).get("qualified_balance", 0) > 0:
                rmd_result = await asyncio.to_thread(
                    rmd_handler,
                    {"calculations_input": consolidated_data.get("calculations_input", {})},
                    context,
                )

            # Persist
            redtail_contact_id = redtail_result.get("contact_id")
            snapshot = persist_extraction_results(
                db=self.db,
                consolidated_data=consolidated_data,
                redtail_contact_id=redtail_contact_id,
                meeting_id_str=str(activity_id),
                rmd_calculations=rmd_result.get("rmd_calculations") if rmd_result else None,
            )

            return DataFetchResult(
                status="success",
                activity_id=activity_id,
                entities_created=1,
            )

        except Exception as exc:
            logger.error("StepFunctionDataFetcher failed for %s: %s", activity_id, exc, exc_info=True)
            return DataFetchResult(
                status="failed",
                activity_id=activity_id,
                errors=[str(exc)],
            )
