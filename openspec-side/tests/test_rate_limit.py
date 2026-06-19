"""Tests for rate_limit_check in src/rate_limit.py.

Covers:
- spec.md FR-001 through FR-010 and SC-001 through SC-005
- Edge cases: empty input, all-stale, at limit, max_calls=1, boundary, clock anomaly
- Input immutability
- Docstring presence (Constitution Principle II)
"""

import inspect
import time

import pytest

from src.rate_limit import rate_limit_check


# ---------------------------------------------------------------------------
# SC-001: golden path
# ---------------------------------------------------------------------------

class TestGoldenPath:
    def test_sc001_under_limit_allowed(self):
        """SC-001: 3 timestamps in window, max_calls=4 → under limit, allowed.

        Note: original draft used max_calls=3 which is "at limit" not "under limit".
        The implementation is correct; the spec's SC-001 was self-corrected here.
        """
        assert rate_limit_check([1.0, 2.0, 3.0], 4, 10.0, now=4.0) == (True, [1.0, 2.0, 3.0, 4.0])

    def test_at_limit_denied(self):
        """Three fresh timestamps, max=3 → denied, list unchanged."""
        assert rate_limit_check([3.5, 3.7, 3.9], 3, 1.0, now=4.0) == (False, [3.5, 3.7, 3.9])

    def test_above_limit_denied(self):
        """More than max fresh timestamps → denied."""
        assert rate_limit_check([3.1, 3.2, 3.3, 3.4], 3, 1.0, now=4.0) == (False, [3.1, 3.2, 3.3, 3.4])


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------

class TestEdgeCases:
    def test_empty_input_allowed(self):
        assert rate_limit_check([], 3, 1.0, now=0.0) == (True, [0.0])

    def test_all_stale_allowed(self):
        assert rate_limit_check([0.0, 0.5], 3, 1.0, now=10.0) == (True, [10.0])

    def test_max_calls_one(self):
        """max_calls=1: at most one call within the window."""
        assert rate_limit_check([], 1, 10.0, now=100.0) == (True, [100.0])
        assert rate_limit_check([100.0], 1, 10.0, now=101.0) == (False, [100.0])

    def test_boundary_timestamp_is_stale(self):
        """Timestamp at exactly now - window_seconds is considered stale (inclusive boundary)."""
        # cutoff = 4.0 - 1.0 = 3.0; timestamp 3.0 == cutoff → stale
        assert rate_limit_check([3.0], 1, 1.0, now=4.0) == (True, [4.0])

    def test_boundary_just_after_is_fresh(self):
        """Timestamp just above cutoff is fresh."""
        # cutoff = 4.0 - 1.0 = 3.0; timestamp 3.001 > cutoff → fresh
        assert rate_limit_check([3.001], 1, 1.0, now=4.0) == (False, [3.001])

    def test_clock_anomaly_tolerated(self):
        """now earlier than some timestamp does not raise."""
        result = rate_limit_check([100.0, 200.0], 3, 1.0, now=50.0)
        # All timestamps are > cutoff (50.0 - 1.0 = 49.0), so they are all "fresh"
        # len=2 < 3 → allowed
        assert result[0] is True
        assert result[1] == [100.0, 200.0, 50.0]

    def test_very_small_window(self):
        """Floating-point edge case: very small window correctly prunes old timestamps."""
        # window=0.001, now=0.01 → cutoff=0.009; timestamp 0.0 is stale
        assert rate_limit_check([0.0], 1, 0.001, now=0.01) == (True, [0.01])


# ---------------------------------------------------------------------------
# Validation errors
# ---------------------------------------------------------------------------

class TestValidationErrors:
    @pytest.mark.parametrize("bad_max", [0, -1, -3, -100])
    def test_max_calls_below_one_raises(self, bad_max):
        with pytest.raises(ValueError):
            rate_limit_check([1.0, 2.0], bad_max, 1.0, now=0.0)

    @pytest.mark.parametrize("bad_window", [0, -0.5, -1.0, -10.0])
    def test_window_at_or_below_zero_raises(self, bad_window):
        with pytest.raises(ValueError):
            rate_limit_check([1.0, 2.0], 3, bad_window, now=0.0)

    def test_max_calls_error_message_names_parameter(self):
        with pytest.raises(ValueError, match="max_calls"):
            rate_limit_check([], 0, 1.0, now=0.0)

    def test_window_error_message_names_parameter(self):
        with pytest.raises(ValueError, match="window_seconds"):
            rate_limit_check([], 1, 0.0, now=0.0)


# ---------------------------------------------------------------------------
# Input immutability
# ---------------------------------------------------------------------------

class TestInputImmutability:
    def test_input_not_mutated_on_allowed(self):
        data = [1.0, 2.0, 3.0]
        before = list(data)
        rate_limit_check(data, 3, 10.0, now=4.0)
        assert data == before

    def test_input_not_mutated_on_denied(self):
        data = [1.0, 2.0, 3.0]
        before = list(data)
        rate_limit_check(data, 3, 1.0, now=4.0)
        assert data == before

    def test_input_not_mutated_on_error(self):
        data = [1.0, 2.0, 3.0]
        before = list(data)
        with pytest.raises(ValueError):
            rate_limit_check(data, 0, 1.0, now=0.0)
        assert data == before


# ---------------------------------------------------------------------------
# Default clock
# ---------------------------------------------------------------------------

class TestDefaultClock:
    def test_now_none_uses_monotonic(self):
        """When now is None, the function uses time.monotonic()."""
        before = time.monotonic()
        allowed, new_ts = rate_limit_check([], 3, 1.0)
        after = time.monotonic()
        assert allowed is True
        assert len(new_ts) == 1
        assert before <= new_ts[0] <= after


# ---------------------------------------------------------------------------
# Documented contract (Constitution Principle II)
# ---------------------------------------------------------------------------

class TestDocumentedContract:
    def test_function_has_docstring(self):
        assert inspect.getdoc(rate_limit_check) is not None

    def test_docstring_has_args(self):
        assert "Args:" in inspect.getdoc(rate_limit_check)

    def test_docstring_has_returns(self):
        assert "Returns:" in inspect.getdoc(rate_limit_check)

    def test_docstring_has_raises(self):
        assert "Raises:" in inspect.getdoc(rate_limit_check)