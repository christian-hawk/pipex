"""Unit tests for deep_diff_payload function."""

import pytest

from src.services.compass import deep_diff_payload


class TestDeepDiffNoneGuard:
    """Error paths: None input raises TypeError."""

    def test_old_is_none_raises_type_error(self) -> None:
        with pytest.raises(TypeError):
            deep_diff_payload(None, {"a": 1})

    def test_new_is_none_raises_type_error(self) -> None:
        with pytest.raises(TypeError):
            deep_diff_payload({"a": 1}, None)
