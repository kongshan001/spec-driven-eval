# Proposal: add-rate-limit-check

## Why

The utility library currently has no rate-limiting primitive. Developers
calling rate-limited external APIs (HTTP, message queues) keep re-implementing
sliding-window gates. A canonical pure-function implementation eliminates that
duplication, follows the existing pure-function style (`utils.median_filter`),
and provides a foundation for future variants (token bucket, leaky bucket).

## What Changes

- Add `src/rate_limit.py` exposing a single top-level function
  `rate_limit_check(timestamps, max_calls, window_seconds, now=None)`.
- Add `tests/test_rate_limit.py` with parametrized pytest cases.
- No changes to existing modules or `src/__init__.py`.
- No new runtime dependencies (Python 3.9+ stdlib only).

## Capabilities

### New Capabilities

- `rate-limit-check`: Sliding-window rate limiter as a pure function. Prunes
  stale timestamps, checks if `len(pruned) < max_calls`, optionally appends
  `now`. Returns `(allowed, updated_timestamps)`.

### Modified Capabilities

(none — this is a new feature; no existing spec requirements change)

## Impact

- **Code**: 1 new file under `src/` (~20 lines), 1 new file under `tests/`
  (~120 lines). Zero edits to existing files.
- **APIs**: Adds `from src.rate_limit import rate_limit_check`. No existing
  imports change.
- **Dependencies**: None. Stdlib only (`time.monotonic`).
- **Performance**: O(n) per call where n = `len(timestamps)`. Sufficient for
  utility scale.
- **Docs**: Function's docstring is the public contract per project convention.