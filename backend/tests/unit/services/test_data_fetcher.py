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


class TestMockDataFetcherHappyPath:

    @pytest.mark.asyncio
    async def test_returns_success_by_default(self) -> None:
        fetcher = MockDataFetcher()
        result = await fetcher.fetch_data_for_activity(uuid4())
        assert result.status == "success"

    @pytest.mark.asyncio
    async def test_fetch_is_async(self) -> None:
        import asyncio
        fetcher = MockDataFetcher()
        coro = fetcher.fetch_data_for_activity(uuid4())
        assert asyncio.iscoroutine(coro)
        await coro

    @pytest.mark.asyncio
    async def test_result_tracks_activity_id(self) -> None:
        fetcher = MockDataFetcher()
        activity_id = uuid4()
        result = await fetcher.fetch_data_for_activity(activity_id)
        assert result.activity_id == activity_id
