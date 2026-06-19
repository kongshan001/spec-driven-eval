# Data Model: Add `rate_limit_check` utility

**Date**: 2026-06-19
**Feature**: 001-rate-limit-check

## Overview

Pure function with 4 parameters and 1 return value. No persistent state, no
entities, no DB.

## Parameters

### `timestamps: list[float]`

- **Type**: `list[float]`
- **Mutability**: caller-owned. The function MUST NOT modify the list (FR-004).
- **Sort order**: assumed ascending. Not validated.
- **Empty allowed**: yes. Returns `(True, [now])`.
- **Validation**: none performed by the function.

### `max_calls: int`

- **Type**: `int`
- **Constraints**: `>= 1`
- **Validation**: raises `ValueError` if `< 1` (FR-003).

### `window_seconds: float`

- **Type**: `float`
- **Constraints**: `> 0`
- **Validation**: raises `ValueError` if `<= 0` (FR-003).

### `now: float | None`

- **Type**: `float` or `None`
- **Default**: `time.monotonic()` when `None` (FR-008).
- **Mutability**: read-only.

## Output

### Return value: `tuple[bool, list[float]]`

- **First element (`allowed`)**: `True` if a new call fits in the window, `False` otherwise.
- **Second element (`updated_timestamps`)**: 
  - If `allowed`: `pruned + [now]`
  - If not `allowed`: `pruned` (no new timestamp appended)
  - `pruned` = `[t for t in timestamps if t > now - window_seconds]`

## Errors

| Condition | Exception | Message pattern |
|---|---|---|
| `max_calls < 1` | `ValueError` | `"max_calls must be >= 1, got {value}"` |
| `window_seconds <= 0` | `ValueError` | `"window_seconds must be > 0, got {value}"` |

## Relationships

None. This function has no cross-references to other functions in the library.

## State Transitions

None — function is stateless.