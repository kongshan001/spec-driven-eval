---
description: "Task list for the rate_limit_check feature"
---

# Tasks: Add `rate_limit_check` utility

**Input**: Design documents from `/specs/001-rate-limit-check/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, quickstart.md ✅
**Tests**: Yes — table-driven pytest cases (per spec SC-003 and Constitution III)

## Format: `[ID] [P?] [Story] Description`

---

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Verify `pytest` is available; capture version
- [ ] T002 [P] Confirm `src/` and `tests/` directories exist

**Checkpoint**: Project ready.

---

## Phase 2: Foundational (Blocking Prerequisites)

> No blocking prerequisites.

**Checkpoint**: Foundation ready.

---

## Phase 3: User Story 1 - Rate-limit a sequence of API calls (Priority: P1) 🎯 MVP

**Goal**: Deliver `from src.rate_limit import rate_limit_check` with a passing pytest suite.

**Independent Test**: `pytest tests/test_rate_limit.py -v` exits 0; SC-001 golden path returns `(True, [1.0, 2.0, 3.0, 4.0])`.

### Tests for User Story 1 (REQUIRED per Constitution III) ⚠️

> Write tests FIRST, ensure they FAIL, then implement.

- [ ] T003 [P] [US1] Create `tests/test_rate_limit.py` with `@pytest.mark.parametrize` cases:
  - golden path: `rate_limit_check([1.0, 2.0, 3.0], 3, 10.0, now=4.0) == (True, [1.0, 2.0, 3.0, 4.0])`
  - empty input returns `(True, [now])`
  - all-stale timestamps → allowed, list equals `[now]`
  - at limit (3 fresh timestamps, max=3) → `(False, pruned)`
  - max_calls=1, at limit → denied
  - `max_calls < 1` raises `ValueError` (parametrize over 0, -1, -3)
  - `window_seconds <= 0` raises `ValueError` (parametrize over 0, -0.5, -10)
  - error messages name the offending parameter
  - input list not mutated
  - `now=None` works (use a small monkeypatched clock or accept the call succeeds)
  - boundary: timestamp exactly at cutoff (`now - window_seconds`) is stale
  - clock anomaly: `now < some timestamp` does not raise
- [ ] T004 [US1] Run `pytest tests/test_rate_limit.py -v` and confirm all tests FAIL (function does not exist)

### Implementation for User Story 1

- [ ] T005 [US1] Create `src/rate_limit.py` with `def rate_limit_check(timestamps, max_calls, window_seconds, now=None) -> tuple[bool, list[float]]`:
  - docstring with `Args:`, `Returns:`, `Raises:` (FR-009)
  - raise `ValueError` for `max_calls < 1` (FR-003)
  - raise `ValueError` for `window_seconds <= 0` (FR-003)
  - `now = time.monotonic()` if `now is None` (FR-008)
  - `cutoff = now - window_seconds`
  - `pruned = [t for t in timestamps if t > cutoff]` (FR-005)
  - if `len(pruned) < max_calls`: return `(True, pruned + [now])` (FR-006)
  - else: return `(False, pruned)` (FR-007)
  - never mutate `timestamps` (FR-004)
- [ ] T006 [US1] Run `pytest tests/test_rate_limit.py -v` and confirm all tests PASS
- [ ] T007 [US1] Verify SC-001 golden path from fresh interpreter

**Checkpoint**: User Story 1 fully functional, MVP delivered.

---

## Phase 4: Polish & Cross-Cutting Concerns

- [ ] T008 Run the `quickstart.md` validation script
- [ ] T009 Run full project test suite (`pytest tests/ -q`) — confirm no regression
- [ ] T010 Verify `requirements*.txt` and `pyproject.toml` were NOT modified (Constitution IV)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: No work
- **User Story 1 (Phase 3)**: Tests (T003) → Confirm fail (T004) → Implement (T005) → Confirm pass (T006) → Verify golden (T007)
- **Polish (Phase 4)**: Depends on US1 completion

### Within Phase 3

```
T003 (write tests) ──► T004 (run, confirm fail) ──► T005 (implement) ──► T006 (run, confirm pass) ──► T007 (golden path)
```

T003 and T005 touch different files but Constitution III (Test-First) forbids parallel execution.

---

## Parallel Opportunities

- T001 and T002 in Phase 1 (different commands, no file conflict)

---

## Notes

- [P] tasks = different files, no dependencies
- [US1] label maps every Phase 3 task to the only user story
- Verify tests fail (T004) before implementing (T005) — Constitution III requires it
- Avoid: importing `bisect` (KISS), `time.time` (clock skew), class-based wrapper (Principle V)