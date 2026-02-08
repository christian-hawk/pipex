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


class TestDeepDiffMissingKeys:
    """Edge cases: keys present in only one dict."""

    def test_key_removed_reports_from_value_to_none(self) -> None:
        old = {"a": 1, "b": 2}
        new = {"a": 1}
        result = deep_diff_payload(old, new)
        assert len(result) == 1
        assert result[0]["field"] == "b"
        assert result[0]["from"] == 2
        assert result[0]["to"] is None

    def test_key_added_reports_from_none_to_value(self) -> None:
        old = {"a": 1}
        new = {"a": 1, "b": 2}
        result = deep_diff_payload(old, new)
        assert len(result) == 1
        assert result[0]["field"] == "b"
        assert result[0]["from"] is None
        assert result[0]["to"] == 2


class TestDeepDiffHappyPath:
    """Happy paths: identical dicts, scalar changes, nested, lists."""

    def test_identical_empty_dicts_returns_empty(self) -> None:
        assert deep_diff_payload({}, {}) == []

    def test_identical_non_empty_dicts_returns_empty(self) -> None:
        data = {"a": 1, "b": {"c": 2}, "d": [1, 2, 3]}
        assert deep_diff_payload(data, dict(data)) == []

    def test_top_level_scalar_change(self) -> None:
        old = {"name": "Alice", "age": 30}
        new = {"name": "Alice", "age": 31}
        result = deep_diff_payload(old, new)
        assert len(result) == 1
        assert result[0]["field"] == "age"
        assert result[0]["from"] == 30
        assert result[0]["to"] == 31

    def test_nested_dict_change_uses_dot_path(self) -> None:
        old = {"household": {"netWorth": {"amount": 847230}}}
        new = {"household": {"netWorth": {"amount": 852105}}}
        result = deep_diff_payload(old, new)
        assert len(result) == 1
        assert result[0]["field"] == "household.netWorth.amount"
        assert result[0]["from"] == 847230
        assert result[0]["to"] == 852105

    def test_deeply_nested_three_levels(self) -> None:
        old = {"a": {"b": {"c": {"d": 1}}}}
        new = {"a": {"b": {"c": {"d": 2}}}}
        result = deep_diff_payload(old, new)
        assert len(result) == 1
        assert result[0]["field"] == "a.b.c.d"
        assert result[0]["from"] == 1
        assert result[0]["to"] == 2

    def test_list_compared_atomically(self) -> None:
        old = {"items": [1, 2, 3]}
        new = {"items": [1, 2, 4]}
        result = deep_diff_payload(old, new)
        assert len(result) == 1
        assert result[0]["field"] == "items"
        assert result[0]["from"] == [1, 2, 3]
        assert result[0]["to"] == [1, 2, 4]
