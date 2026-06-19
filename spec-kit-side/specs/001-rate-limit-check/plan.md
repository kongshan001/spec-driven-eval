# Implementation Plan: Add `rate_limit_check` utility

**Branch**: `001-rate-limit-check` | **Date**: 2026-06-19 | **Spec**: [spec.md](./spec.md)

## Summary

Add a single pure function `rate_limit_check(timestamps, max_calls, window_seconds, now=None) -> tuple[bool, list[float]]` to the existing Python utility library at `src/rate_limit.py`, plus a parametrized pytest suite at `tests/test_rate_limit.py`. The function is a sliding-window rate limiter: prune stale timestamps, check if the remaining count is below the limit, optionally append `now`. Zero new dependencies.

## Technical Context

**Language/Version**: Python 3.9+
**Primary Dependencies**: Python stdlib only (`time.monotonic`, no other imports)
**Storage**: N/A (pure function, no I/O)
**Testing**: pytest with `@pytest.mark.parametrize`
**Target Platform**: Any platform with Python 3.9+
**Project Type**: library (existing flat utility library under `src/`)
**Performance Goals**: O(n) per call where n = `len(timestamps)`. The function is called per-request, so latency matters. With small n (≤ max_calls), this is essentially free. No need for bisect optimization at v1.
**Constraints**:
- Python 3.9+ stdlib only
- Must not mutate input (per FR-004)
- Match style of `utils.median_filter` (Constitution Principle V)
**Scale/Scope**: Single function, ~15 lines, ~15 test cases.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Evidence |
|---|---|---|
| I. Pure Functions First | ✅ PASS | `rate_limit_check` is referentially transparent; only side effect is the optional `time.monotonic()` call when `now=None`. |
| II. Documented Contracts | ✅ PASS | Plan includes docstring requirement (FR-009) with `Args:`/`Returns:`/`Raises:`. |
| III. Test-First | ✅ PASS | Tests file `tests/test_rate_limit.py` will be written before implementation. |
| IV. Stdlib-Only Dependencies | ✅ PASS | No new dependencies. Uses `time.monotonic()` and built-in list operations. |
| V. Style Consistency | ✅ PASS | Top-level `def`, no classes, short body. Pattern mirrors `utils.median_filter`. |

## Project Structure

### Documentation (this feature)

```text
specs/001-rate-limit-check/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── tasks.md             # Phase 2 output
└── checklists/requirements.md
```

### Source Code (repository root)

```text
src/
├── median.py                # existing
├── median_filter?           # (lives in utils.py)
├── gaussian_noise.py        # existing
├── moving_average.py        # existing
├── rate_limit.py            # NEW
└── ...

tests/
├── test_moving_average.py   # existing
└── test_rate_limit.py       # NEW
```

**Structure Decision**: Option 1 (Single project / flat library). No reorganization.

## Complexity Tracking

> No Constitution violations — table is intentionally empty.

---

# Phase 0 — Research

See [`research.md`](./research.md). Key decisions:
- Linear search for pruning (no bisect optimization at v1)
- Pre-sorted input assumed (caller's contract)
- `time.monotonic()` for default clock (not `time.time()`)

# Phase 1 — Design

See [`data-model.md`](./data-model.md) and [`quickstart.md`](./quickstart.md).
`contracts/` is intentionally empty (same rationale as the moving_average case).

## Final Constitution Re-check

All five principles remain ✅ PASS. No drift.