# rate-limit-check Specification

## Purpose
TBD - created by archiving change add-rate-limit-check. Update Purpose after archive.
## Requirements
### Requirement: Sliding-window rate limit check

The library MUST expose `rate_limit_check(timestamps, max_calls, window_seconds, now=None)`
as a top-level function importable as `from src.rate_limit import rate_limit_check`.
The function MUST return a 2-tuple `(allowed: bool, updated_timestamps: list[float])`.

#### Scenario: Golden path

- **WHEN** the caller invokes `rate_limit_check([1.0, 2.0, 3.0], 4, 10.0, now=4.0)`
- **THEN** the function returns `(True, [1.0, 2.0, 3.0, 4.0])`

> Note: original draft used `max_calls=3` (which puts the call at the limit,
> not under it). Corrected during test-writing. The implementation uses `<`
> not `<=`.

#### Scenario: Empty timestamps

- **WHEN** the caller invokes `rate_limit_check([], 3, 1.0, now=0.0)`
- **THEN** the function returns `(True, [0.0])`

#### Scenario: All timestamps stale

- **WHEN** the caller invokes `rate_limit_check([0.0, 0.5], 3, 1.0, now=10.0)`
- **THEN** the function returns `(True, [10.0])`

### Requirement: Window-size and limit validation

`rate_limit_check` MUST validate its arguments and raise `ValueError` for
invalid values. Both error messages MUST name the offending parameter.

#### Scenario: max_calls below 1 is rejected

- **WHEN** the caller invokes `rate_limit_check([], 0, 1.0, now=0.0)` (or any
  non-positive value)
- **THEN** the function raises `ValueError` with a message containing "max_calls"

#### Scenario: window_seconds at or below 0 is rejected

- **WHEN** the caller invokes `rate_limit_check([], 1, 0.0, now=0.0)` (or any
  non-positive value)
- **THEN** the function raises `ValueError` with a message containing "window_seconds"

### Requirement: Stale-timestamp pruning

Timestamps at or before `now - window_seconds` MUST be excluded from the
limit check and from the returned list. The boundary is inclusive.

#### Scenario: Boundary timestamp at exactly the cutoff is stale

- **WHEN** the caller invokes `rate_limit_check([3.0], 1, 1.0, now=4.0)` (the
  timestamp 3.0 equals `now - window_seconds`)
- **THEN** the function returns `(True, [4.0])` — 3.0 is stale, so the call fits

### Requirement: Limit enforcement

When the count of in-window timestamps reaches `max_calls`, the function MUST
deny the call and return the pruned list without appending `now`.

#### Scenario: At limit with all fresh timestamps

- **WHEN** the caller invokes `rate_limit_check([3.5, 3.7, 3.9], 3, 1.0, now=4.0)`
- **THEN** the function returns `(False, [3.5, 3.7, 3.9])`

#### Scenario: max_calls=1 allows only one call at a time

- **WHEN** the caller invokes `rate_limit_check([], 1, 10.0, now=100.0)` and
  then `rate_limit_check([100.0], 1, 10.0, now=101.0)`
- **THEN** the first call returns `(True, [100.0])` and the second returns
  `(False, [100.0])`

### Requirement: Input immutability

The function MUST NOT mutate the input `timestamps` list, on either the
allowed or denied path.

#### Scenario: Input not mutated on allowed call

- **WHEN** the caller invokes `rate_limit_check([1.0, 2.0], 3, 10.0, now=4.0)`
  and stores the result
- **THEN** the original `timestamps` list is unchanged

#### Scenario: Input not mutated on denied call

- **WHEN** the caller invokes `rate_limit_check([1.0, 2.0, 3.0], 3, 10.0, now=4.0)`
  and the function returns `(False, ...)`
- **THEN** the original `timestamps` list is unchanged

### Requirement: Default clock

When `now` is not provided, the function MUST use `time.monotonic()`.

#### Scenario: now=None uses monotonic clock

- **WHEN** the caller invokes `rate_limit_check([], 3, 1.0)` (no `now` argument)
- **THEN** the function returns `(True, [t])` where `t` is the result of
  `time.monotonic()` at call time (verify by capturing before/after)

### Requirement: Clock anomaly tolerance

The function MUST NOT raise when `now` is earlier than some timestamp in the
input (e.g., due to NTP correction).

#### Scenario: now earlier than some timestamp does not raise

- **WHEN** the caller invokes `rate_limit_check([100.0, 200.0], 3, 1.0, now=50.0)`
- **THEN** the function returns without raising; all timestamps are after
  `now` but the function does not flag this as an error

### Requirement: Documented contract

The function MUST carry a docstring with `Args:`, `Returns:`, and `Raises:`
sections.

#### Scenario: Docstring has the three required sections

- **WHEN** a caller introspects the function via `inspect.getdoc(rate_limit_check)`
- **THEN** the docstring contains the strings "Args:", "Returns:", and "Raises:"

