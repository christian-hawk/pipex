"""Unit tests for DataFetcher service protocol and mock implementation."""

from uuid import uuid4

import pytest

from src.services.data_fetcher import MockDataFetcher


class TestMockDataFetcherErrors:

    @pytest.mark.asyncio
    async def test_simulate_failure_returns_failed_status(self) -> None:
        fetcher = MockDataFetcher(simulate_failure=True)
        result = await fetcher.fetch_data_for_activity(uuid4())
        assert result.status == "failed"

    @pytest.mark.asyncio
    async def test_simulate_failure_includes_error_message(self) -> None:
        fetcher = MockDataFetcher(simulate_failure=True)
        result = await fetcher.fetch_data_for_activity(uuid4())
        assert len(result.errors) > 0
