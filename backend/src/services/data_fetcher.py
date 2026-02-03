"""Data fetcher service interface for Step Function integration."""

from typing import Protocol
from uuid import UUID

from src.schemas.compass import DataFetchResult


class DataFetcherService(Protocol):

    async def fetch_data_for_activity(self, activity_id: UUID) -> DataFetchResult:
        ...


class MockDataFetcher:

    def __init__(self, simulate_failure: bool = False) -> None:
        self.simulate_failure = simulate_failure

    async def fetch_data_for_activity(self, activity_id: UUID) -> DataFetchResult:
        if self.simulate_failure:
            return DataFetchResult(status="failed", activity_id=activity_id, errors=["Simulated failure"])
        return DataFetchResult(status="success", activity_id=activity_id)
