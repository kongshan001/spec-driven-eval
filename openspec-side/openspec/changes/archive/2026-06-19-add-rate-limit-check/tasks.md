# Tasks: add-rate-limit-check

## 1. Tests (TDD — write first, confirm fail)

- [ ] 1.1 Create `tests/test_rate_limit.py` with `@pytest.mark.parametrize` cases:
  - Golden path: `rate_limit_check([1.0, 2.0, 3.0], 3, 10.0, now=4.0) == (True, [1.0, 2.0, 3.0, 4.0])`
  - Empty input returns `(True, [now])`
  - All-stale timestamps → `(True, [now])`
  - At limit (3 fresh, max=3) → `(False, [t1, t2, t3])`
  - max_calls=1, at limit → denied
  - max_calls < 1 raises ValueError (parametrize over 0, -1, -3)
  - window_seconds <= 0 raises ValueError (parametrize over 0, -0.5, -10)
  - error messages name the offending parameter
  - input list not mutated (allowed + denied paths)
  - now=None works (use monkeypatched time.monotonic OR accept the call succeeds)
  - boundary: timestamp exactly at cutoff (`now - window_seconds`) is stale
  - clock anomaly: `now < some timestamp` does not raise
  - docstring presence check (Args/Returns/Raises)
- [ ] 1.2 Run `pytest tests/test_rate_limit.py -v` and confirm all tests FAIL

## 2. Implementation

- [ ] 2.1 Create `src/rate_limit.py` with `def rate_limit_check(timestamps, max_calls, window_seconds, now=None) -> tuple[bool, list[float]]`:
  - docstring with `Args:`, `Returns:`, `Raises:` sections
  - raise `ValueError` for `max_calls < 1` (with parameter name in message)
  - raise `ValueError` for `window_seconds <= 0` (with parameter name in message)
  - `now = time.monotonic()` if `now is None`
  - `cutoff = now - window_seconds`
  - `pruned = [t for t in timestamps if t > cutoff]`
  - if `len(pruned) < max_calls`: return `(True, pruned + [now])`
  - else: return `(False, pruned)`
  - never mutate `timestamps`
- [ ] 2.2 Run `pytest tests/test_rate_limit.py -v` and confirm all tests PASS
- [ ] 2.3 Run SC-001 golden path from fresh interpreter

## 3. Validation

- [ ] 3.1 Run full project test suite (`pytest tests/ -q`) — confirm zero regressions
- [ ] 3.2 Run `openspec validate add-rate-limit-check` — confirm valid
- [ ] 3.3 Run `openspec archive add-rate-limit-check -y` — archive the change