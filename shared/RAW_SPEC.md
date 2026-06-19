# Raw spec: `rate_limit_check` (sliding-window rate limiter)

> This is the source-of-truth feature description. Both Spec Kit and OpenSpec
> will receive this as input and produce their own format-specific artifacts.

## Goal

Add a pure-function sliding-window rate limiter to the utility library.
Given a list of past call timestamps and configuration, decide whether a new
call fits within the window; if so, return the updated timestamp list.

This is a **pure function**: the caller owns the timestamp list, the function
is referentially transparent (modulo the optional `now` argument defaulting to
`time.monotonic()`).

## Signature

```python
def rate_limit_check(
    timestamps: list[float],
    max_calls: int,
    window_seconds: float,
    now: float | None = None,
) -> tuple[bool, list[float]]:
    ...
```

## Behavior

1. **Window pruning**: timestamps older than `now - window_seconds` are removed.
2. **Limit check**: if `len(timestamps_after_pruning) < max_calls`, the call is allowed.
3. **State update**: if allowed, append `now` to the (pruned) timestamps and return as
   the new state. If denied, return the pruned timestamps (without appending).

## Validation

- `max_calls` MUST be `>= 1`; otherwise raise `ValueError`.
- `window_seconds` MUST be `> 0`; otherwise raise `ValueError`.
- Error messages MUST name the offending parameter and value.

## Edge cases (must be tested)

- Empty `timestamps` → allowed, new list contains only `now`.
- All timestamps inside window, `len >= max_calls` → denied, list pruned to in-window only.
- All timestamps outside window → allowed, list equals `[now]`.
- `now` exactly equals `now - window_seconds` of an existing timestamp → that timestamp
  is at the boundary; per `time.monotonic()` semantics, "stale" means `<= cutoff` (so
  a timestamp exactly at the cutoff is considered stale).
- `max_calls == 1` → only one call at a time.
- `now` earlier than some timestamp (clock anomaly) → tolerate; do not raise.
- `now` not provided → use `time.monotonic()`.

## Constraints

- **Stdlib only** (Constitution Principle IV).
- **Pure function**: input list MUST NOT be mutated.
- **Top-level `def`**, no classes, no module-level mutable state (Constitution Principle V).
- **Docstring with `Args:`, `Returns:`, `Raises:`** (Constitution Principle II).
- **Match style of `utils.median_filter`** — short body, list comprehensions preferred over
  loops, stdlib `bisect` or simple linear search acceptable.

## Out of scope (explicitly)

- Thread-safe access to the timestamp list (caller's responsibility).
- Persistence of timestamps across process restarts.
- Multiple named buckets (e.g., per-user rate limits) — the function operates on a
  single shared timestamp list; the caller scopes it.
- Distributed rate limiting (Redis, etc.).
- Token-bucket or leaky-bucket variants.