# Walkthrough: Spec Kit side

How the `rate_limit_check` feature was built under **github/spec-kit v0.11.2**.

## 0. Setup

```bash
# Install CLI (one-time, requires uv)
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git@v0.11.2

# Initialize project
cd /tmp/eval-sk
specify init . --integration claude --force
```

`specify init` creates:
- `.specify/memory/constitution.md` (template, filled in step 1)
- `.specify/scripts/`, `.specify/templates/`, `.specify/extensions/`
- `.claude/skills/speckit-*` (10 slash command skills)

## 1. Constitution (`.specify/memory/constitution.md`)

**Reused from** the prior eval (`speckit-case-study/.specify/memory/constitution.md`),
which had already been validated for this codebase's character. Five principles:

1. Pure Functions First
2. Documented Contracts
3. Test-First (NON-NEGOTIABLE)
4. Stdlib-Only Dependencies
5. Style Consistency

The Constitution is project-wide (not per-feature). It carries across
features and is referenced by every plan's Constitution Check.

## 2. Spec (`specs/001-rate-limit-check/spec.md`)

Wrote from `shared/RAW_SPEC.md`. 7 functional requirements, 5 success criteria,
8 edge cases, 4 assumptions.

**Key choices:**
- **P1 user story** ("rate-limit a sequence of API calls") — single story.
- **FR-001 to FR-007** map directly to the raw spec's behavior + validation rules.
- **SC-001** initially wrote the wrong expected output. Caught during plan
  phase — see "Spec bug caught" below.

## 3. Plan (`specs/001-rate-limit-check/plan.md`)

Includes a **Constitution Check table** mapping each of the 5 principles to
evidence in this feature. This is what makes the Constitution load-bearing
instead of decorative.

Phase 0 / Phase 1 references point to `research.md`, `data-model.md`, and
`quickstart.md`.

## 4. Research (`specs/001-rate-limit-check/research.md`)

5 design decisions, each with **rejected alternatives**:

| Decision | Choice | Rejected |
|----------|--------|----------|
| Pruning algorithm | Linear search | `bisect`, deque |
| Boundary semantics | Inclusive (`<=` cutoff) | Exclusive, float tolerance |
| Default clock | `time.monotonic()` | `time.time_ns`, no default |
| API shape | Pure function returning tuple | Class wrapper, mutable input, split functions |
| Validation timing | Eager (on call) | Lazy, `assert` |

The rejected-alternatives column is the most valuable part for future readers.
"Why didn't they just use `bisect`?" → "Linear search is O(n) where n is
bounded by max_calls; the optimization is unnecessary." Right there.

## 5. Data model (`specs/001-rate-limit-check/data-model.md`)

Documents the 4 parameters and 1 return value as a table. Includes the error
table (`max_calls < 1` → `ValueError`, etc.). No new entities, no DB.

## 6. Quickstart (`specs/001-rate-limit-check/quickstart.md`)

5 runnable Python snippets that exercise the contract end-to-end. **This is
where the SC-001 spec bug was caught.**

### Spec bug caught: SC-001 off-by-one

**Initial draft** of SC-001:

> `rate_limit_check([1.0, 2.0, 3.0], 3, 10.0, now=4.0) == (True, [1.0, 2.0, 3.0, 4.0])`

The boundary math:
- `cutoff = 4.0 - 10.0 = -6.0`
- `pruned = [1.0, 2.0, 3.0]` (all > -6.0)
- `len(pruned) = 3, max_calls = 3`
- `3 < 3` is `False` → **denied**, not allowed

The spec's "under limit" was actually "at limit". The implementation is
correct (`<` not `<=`). The spec was wrong.

**Fixed** by changing `max_calls=3` to `max_calls=4`:

> `rate_limit_check([1.0, 2.0, 3.0], 4, 10.0, now=4.0) == (True, [1.0, 2.0, 3.0, 4.0])`

This is exactly the value of the `quickstart.md` discipline — hand-computing
the expected output forces the spec author to face the boundary math.

## 7. Tasks (`specs/001-rate-limit-check/tasks.md`)

10 tasks across 4 phases, with strict TDD ordering:

```
Phase 1: Setup
  T001 verify pytest
  T002 confirm src/ and tests/ exist
Phase 2: Foundational
  (no work)
Phase 3: User Story 1 (P1) MVP
  T003 [P] [US1] write tests in tests/test_rate_limit.py
  T004 [US1] run pytest, confirm FAIL
  T005 [US1] implement in src/rate_limit.py
  T006 [US1] run pytest, confirm PASS
  T007 [US1] verify SC-001 from fresh interpreter
Phase 4: Polish
  T008 quickstart validation
  T009 full test suite (no regression)
  T010 no deps modified
```

The ordering is the value — T003 → T004 → T005 → T006 enforces red-green-refactor.

## 8. Implementation (TDD)

### T003: write tests

28 parametrized test cases across 6 test classes:
- `TestGoldenPath` (3) — under-limit allowed, at-limit denied, above-limit denied
- `TestEdgeCases` (7) — empty, all-stale, max=1, boundary inclusive, boundary
  just-after, clock anomaly, very small window
- `TestValidationErrors` (6) — max_calls < 1 (4 params), window <= 0 (4 params)
- `TestInputImmutability` (3) — allowed path, denied path, error path
- `TestDefaultClock` (1) — `now=None` uses `time.monotonic()`
- `TestDocumentedContract` (4) — docstring has Args/Returns/Raises

### T004: confirm fail

```
ModuleNotFoundError: No module named 'src.rate_limit'
```

Red phase confirmed.

### T005: implement

```python
import time

def rate_limit_check(timestamps, max_calls, window_seconds, now=None):
    if max_calls < 1:
        raise ValueError(f"max_calls must be >= 1, got {max_calls}")
    if window_seconds <= 0:
        raise ValueError(f"window_seconds must be > 0, got {window_seconds}")
    if now is None:
        now = time.monotonic()
    cutoff = now - window_seconds
    pruned = [t for t in timestamps if t > cutoff]
    if len(pruned) < max_calls:
        return True, pruned + [now]
    return False, pruned
```

23 lines including docstring. Stdlib only. Pure function.

### T006: confirm pass

```
28 passed in 0.08s
```

Green. The implementation matches the (corrected) spec.

## 9. Polish

- T008: quickstart validation script ran without errors.
- T009: full test suite — 28 passed.
- T010: no requirements files modified (none existed).

## What Spec Kit got right

- **Forced a Constitution** that the Plan had to reference. Made the rules
  load-bearing.
- **Quickstart caught the SC-001 bug** before any code was written.
- **Strict TDD ordering** in tasks.md (T003→T004→T005) prevented "tests pass
  on first run" theater.
- **Research log with rejected alternatives** is the most valuable artifact
  for future maintainers.

## What Spec Kit got wrong (for this feature)

- **8 artifacts for 28 lines of code** is a lot. The Constitution + spec +
  plan + research + data-model + quickstart + tasks + checklist totals 553
  lines. The actual code is 23 lines.
- **11 slash commands** — most features use 4-5; the rest are situational.
  Newcomers have to read 11 docstrings to know which to use.
- **No archive concept** — the change artifacts live in `specs/001-...`
  forever. For a long-running project, the directory grows without bound.

## Time invested (approximate)

- Setup: 30s (`specify init`)
- Constitution: 0s (reused from prior eval)
- Spec + plan + research + data-model + quickstart + tasks + checklist: ~5 min
- Implementation + tests: ~3 min
- Polish: ~1 min
- **Total: ~10 min from zero to 28 passing tests**

The same workflow on a multi-week feature would scale: more time on each
artifact, but the artifact ratio (lines per line of code) stays similar.