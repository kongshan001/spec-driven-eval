# Quickstart: Validate the `rate_limit_check` feature

**Date**: 2026-06-19
**Feature**: 001-rate-limit-check

## Prerequisites

- Python 3.9+ on `PATH`
- `pytest` installed (`pip install pytest`)

## Step 1 — Confirm the function is importable

```bash
$ python -c "from src.rate_limit import rate_limit_check; print(rate_limit_check)"
<function rate_limit_check at 0x...>
```

## Step 2 — Run the golden path (SC-001)

```bash
$ python -c "
from src.rate_limit import rate_limit_check
allowed, new_ts = rate_limit_check([1.0, 2.0, 3.0], 3, 10.0, now=4.0)
print(allowed, new_ts)
"
True [1.0, 2.0, 3.0, 4.0]
```

## Step 3 — Run the denial case

```bash
$ python -c "
from src.rate_limit import rate_limit_check
# 3 timestamps all within window [3.0, 4.0]; limit is 3 → denied
allowed, new_ts = rate_limit_check([3.5, 3.7, 3.9], 3, 1.0, now=4.0)
print(allowed, new_ts)
"
False [3.5, 3.7, 3.9]
```

## Step 4 — Edge cases

```bash
$ python <<'EOF'
from src.rate_limit import rate_limit_check

# Empty input
assert rate_limit_check([], 3, 1.0, now=0.0) == (True, [0.0])

# max_calls=1: at most one call within window
assert rate_limit_check([], 1, 10.0, now=100.0) == (True, [100.0])
allowed, _ = rate_limit_check([100.0], 1, 10.0, now=101.0)
assert allowed is False

# Validation errors
try:
    rate_limit_check([], 0, 1.0, now=0.0)
except ValueError as e:
    assert "max_calls" in str(e), e

try:
    rate_limit_check([], 1, 0.0, now=0.0)
except ValueError as e:
    assert "window_seconds" in str(e), e

# Input not mutated
data = [1.0, 2.0, 3.0]
before = list(data)
rate_limit_check(data, 1, 10.0, now=4.0)
assert data == before, "Input was mutated!"

print("All edge cases passed")
EOF
```

## Step 5 — Run the full test suite

```bash
$ pytest tests/test_rate_limit.py -v
```

Expected: all parametrized cases pass, exit code 0.