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


class TestDeepDiffTypeMismatch:
    """Edge cases: one value is dict, the other is scalar."""

    def test_dict_to_scalar_reports_single_change(self) -> None:
        old = {"a": {"nested": 1}}
        new = {"a": "flat"}
        result = deep_diff_payload(old, new)
        assert len(result) == 1
        assert result[0]["field"] == "a"
        assert result[0]["from"] == {"nested": 1}
        assert result[0]["to"] == "flat"

    def test_scalar_to_dict_reports_single_change(self) -> None:
        old = {"a": "flat"}
        new = {"a": {"nested": 1}}
        result = deep_diff_payload(old, new)
        assert len(result) == 1
        assert result[0]["field"] == "a"
        assert result[0]["from"] == "flat"
        assert result[0]["to"] == {"nested": 1}
