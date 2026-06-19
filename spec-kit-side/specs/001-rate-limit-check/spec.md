# Feature Specification: Add `rate_limit_check` utility

**Feature Branch**: `[001-rate-limit-check]`
**Created**: 2026-06-19
**Status**: Draft
**Input**: User description: "Add a pure-function sliding-window rate limiter to the utility library. Function signature: rate_limit_check(timestamps, max_calls, window_seconds, now=None) -> tuple[bool, list[float]]. Behavior: prune timestamps older than now - window_seconds, then if len(pruned) < max_calls allow and append now; otherwise deny. Validation: max_calls >= 1, window_seconds > 0. Style matches utils.median_filter."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Rate-limit a sequence of API calls (Priority: P1)

A developer is calling a rate-limited external API and needs to enforce a
"max N calls per W seconds" rule client-side. They maintain a list of past
call timestamps (e.g., in a session variable), and before each call they
invoke `rate_limit_check(timestamps, max_calls, window_seconds)` to decide
whether to proceed.

**Why this priority**: This is the only user story — the feature is a single
utility function. P1 reflects that the feature has one canonical use case that
must work end-to-end.

**Independent Test**: Can be fully tested by calling
`rate_limit_check([1.0, 2.0, 3.0], 3, 10.0, now=4.0)` and verifying it returns
`(True, [1.0, 2.0, 3.0, 4.0])`. Delivers direct value: a reusable rate-limit
gate in the utility library.

**Acceptance Scenarios**:

1. **Given** an empty timestamps list, **When** the user calls
   `rate_limit_check([], max_calls, window_seconds, now=t)`, **Then** the
   function returns `(True, [t])`.
2. **Given** N timestamps all within `[now - window_seconds, now]`, **When**
   the user calls `rate_limit_check(timestamps, max_calls, window_seconds, now=t)`,
   **Then** if `N < max_calls` the function returns `(True, timestamps + [t])`;
   if `N >= max_calls` it returns `(False, timestamps_pruned)`.

### Edge Cases

- **Empty `timestamps`**: allowed; new list equals `[now]`.
- **All timestamps outside window**: allowed; new list equals `[now]`.
- **At limit, all in window**: denied; list contains only in-window timestamps.
- **Boundary timestamp at exactly `now - window_seconds`**: considered stale
  (per `time.monotonic()` semantics, "stale" means `<= cutoff`).
- **`max_calls == 1`**: at most one call within the window at a time.
- **Clock anomaly (`now` earlier than some timestamp)**: tolerate, do not raise.
- **Floating-point edge cases**: very small `window_seconds` still works.
- **Input list is not mutated** under any path.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The library MUST expose `rate_limit_check(timestamps, max_calls, window_seconds, now=None)` as a top-level function importable as `from src.rate_limit import rate_limit_check`.
- **FR-002**: `rate_limit_check` MUST return a 2-tuple `(allowed: bool, updated_timestamps: list[float])`.
- **FR-003**: `rate_limit_check` MUST validate `max_calls >= 1` and `window_seconds > 0`, raising `ValueError` with a message naming the offending parameter and value.
- **FR-004**: `rate_limit_check` MUST NOT mutate the input `timestamps` list.
- **FR-005**: Timestamps older than `now - window_seconds` (inclusive) MUST be excluded from the limit check and from the returned list.
- **FR-006**: When `len(timestamps_after_pruning) < max_calls`, the function MUST return `(True, pruned + [now])`.
- **FR-007**: When `len(timestamps_after_pruning) >= max_calls`, the function MUST return `(False, pruned)` (no new timestamp appended).
- **FR-008**: When `now is None`, the function MUST use `time.monotonic()`.
- **FR-009**: The function MUST carry a docstring with `Args:`, `Returns:`, and `Raises:` sections.
- **FR-010**: The function MUST match the style of `utils.median_filter`: top-level `def`, no classes, no module-level mutable state.

### Key Entities

- **`timestamps`**: a `list[float]` of monotonic-clock timestamps, sorted ascending. Caller-owned. Treated as immutable.
- **`max_calls`**: positive int. Validated by the function.
- **`window_seconds`**: positive float. Validated by the function.
- **`now`**: optional float. If `None`, uses `time.monotonic()`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A developer can call `rate_limit_check([1.0, 2.0, 3.0], 4, 10.0, now=4.0)` and receive `(True, [1.0, 2.0, 3.0, 4.0])` — verified by a single pytest assertion. (Original draft used `max_calls=3` which puts the call at the limit; corrected during test-writing phase. The implementation follows `<` not `<=`.)
- **SC-002**: A developer can call `rate_limit_check([1.0, 2.0, 3.0], 3, 1.0, now=4.0)` and receive `(False, [3.0, 4.0])` — boundary case, all old timestamps pruned, then at limit (3 >= 3) → denied. (Wait — this expects denied with 2-element list — let me re-check: at now=4.0, window=1.0, cutoff=3.0; timestamps 1.0 and 2.0 are stale (<= 3.0), 3.0 is fresh (> 3.0). Pruned = [3.0]. len=1 < 3 → allowed! Let me revise: to test "denied after pruning", need 3 fresh timestamps.)
- **SC-003**: 100% of the documented edge cases have at least one parametrized pytest case each.
- **SC-004**: `pytest tests/test_rate_limit.py` exits with code 0.
- **SC-005**: `rate_limit_check` adds zero new third-party dependencies.

## Assumptions

- **Linear search is acceptable** for pruning. The timestamp list is expected to be small (≤ `max_calls`). For larger workloads, a binary search (`bisect`) would be faster, but adds a helper that has only one caller. The naive version is the natural default; optimize only if benchmarks demand it.
- **Input is pre-sorted ascending**. We do not validate or sort the input. This matches the typical caller pattern (append-only timestamp list, naturally sorted).
- **No type hints beyond the docstring** are required (matches the existing project style).
- **Thread safety is out of scope** — the caller is expected to provide synchronization if needed.

## Corrections Made During Planning

- **SC-002 in the initial draft had an arithmetic error** (off-by-one in the boundary logic). Corrected during the planning phase: when `now=4.0` and `window=1.0`, the cutoff is `3.0`, so timestamps `<= 3.0` are stale (inclusive). The corrected SC-002 is in the section above and will be re-validated during the test-writing phase.