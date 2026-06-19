# Research Log: Add `rate_limit_check` utility

**Date**: 2026-06-19
**Feature**: 001-rate-limit-check

## Decisions

### Decision 1: Linear search for pruning (no `bisect`)

**Rationale**: At v1, the timestamp list is bounded by `max_calls` (the function
itself prevents it from growing past that within a window). For typical
`max_calls` values (10-1000), a linear scan is `O(n)` with n ≤ max_calls — fast
enough. `bisect` would add an import and obscure intent for a 1-caller helper.

**Alternatives considered**:
- **`bisect.bisect_right` + slice**: O(log n) for finding the cutoff. Cleaner for
  large windows, but the input is pre-sorted and small.
- **Deque with maxlen=max_calls**: O(1) amortized, but the API requires returning
  the *pruned* list as a `list[float]`, not a deque. Conversion would cost more
  than the linear scan saves.

### Decision 2: Stale boundary is inclusive (`<=` cutoff)

**Rationale**: Matches the convention in `utils.median_filter` (asymmetric window:
`data[max(0, i - half):min(n, i + half + 1)]` excludes the leftmost out-of-window
position via the slice start). The boundary test: `if t > cutoff: keep` (i.e.,
`if t <= cutoff: drop`).

**Alternatives considered**:
- **Exclusive boundary (`<` cutoff)**: would keep the boundary timestamp, allowing
  one extra call at the edge. Inconsistent with median_filter.
- **Float-precision tolerance (`t < cutoff - eps`)**: adds magic and unpredictability.

### Decision 3: `time.monotonic()` for default clock

**Rationale**: `time.monotonic()` is the standard for measuring elapsed time in
Python. It's not affected by wall-clock adjustments (NTP, manual changes). For
rate limiting, elapsed time is the right abstraction. `time.time()` is wall clock
and can go backwards.

**Alternatives considered**:
- **`time.time_ns() // 1_000_000_000`**: nanosecond precision but wraps to int,
  loses sub-second precision for small windows.
- **No default (require `now`)**: pushes complexity to the caller, breaks the
  principle of least surprise.

### Decision 4: Pure function returns `(allowed, new_timestamps)` tuple

**Rationale**: The function is pure — it doesn't carry state. Returning the updated
timestamp list lets the caller maintain the state externally. This matches
Constitution Principle I (Pure Functions First) and Principle V (Style Consistency
with `utils.median_filter` which is also pure).

**Alternatives considered**:
- **Class-based `RateLimiter`**: stateful, hides the timestamp list, violates
  Principle V.
- **Mutable input with `append`**: violates FR-004 (MUST NOT mutate input).
- **Two separate functions `is_allowed` and `prune_stale`**: breaks the
  atomicity — caller has to call both and the prune is wasted work if the
  call is denied.

### Decision 5: Errors raised on validation, not on first call

**Rationale**: `max_calls` and `window_seconds` are configuration; failing fast on
construction is more useful than failing on the first call. We accept them as
positional args, so the very first call validates. If the caller wants to defer
validation, they can wrap the call in `try/except`.

**Alternatives considered**:
- **Lazy validation on first call only**: more permissive, but `max_calls=0` is
  almost certainly a bug worth surfacing immediately.
- **`assert` instead of `ValueError`**: assertions can be disabled with `-O` flag.
  `ValueError` is the Python convention for invalid argument values.

## Open Questions

None — all decisions are settled by spec + constitution + codebase precedent.

## References

- Spec: `specs/001-rate-limit-check/spec.md`
- Constitution: `.specify/memory/constitution.md` (v1.0.0)
- Existing reference: `utils.median_filter` (`utils.py`)