<!-- Sync Impact Report
- Version change: N/A → 1.0.0 (initial ratification, no prior version)
- Modified principles: none (initial draft)
- Added sections: Core Principles (5), Constraints, Quality Gates, Governance
- Removed sections: none
- Templates requiring updates: none on first install
- Deferred TODOs: none
-->

# demo1 Constitution

## Core Principles

### I. Pure Functions First
Every public API in `src/` MUST be a pure function: deterministic, no side effects,
no global state mutation, no I/O. Inputs flow in, outputs flow out. This makes the
library trivially testable, composable, and safe to call from anywhere. Any function
that needs randomness or external state MUST take it as an explicit parameter.

### II. Documented Contracts
Every public function MUST carry a docstring with three sections: `Args:`, `Returns:`,
`Raises:` (only when the function raises). Public signatures MUST include type hints.
Implicit contracts (e.g., "must be sorted") MUST appear in `Args:` text, not only in
code. Rationale: the docstring IS the public API surface; tests and reviewers rely on it.

### III. Test-First (NON-NEGOTIABLE)
Tests MUST be written and approved before implementation. Use `pytest` with
`@pytest.mark.parametrize` for table-driven cases. Each test file under `tests/`
mirrors one `src/` module. Coverage of the public API MUST be 100%; private helpers
MUST have tests when their logic is non-trivial. Red-Green-Refactor cycle is enforced.

### IV. Stdlib-Only Dependencies
The library MUST run on Python 3.9+ stdlib alone. Adding any third-party dependency
is a Constitution violation that requires an amendment. Rationale: zero install
friction, predictable supply chain, easy vendoring.

### V. Style Consistency
New code MUST match the existing `src/median.py` and `src/gaussian_noise.py` style:
top-level `def` functions (no classes), short bodies, `statistics` / standard
library idioms, no premature abstraction. When a pattern would diverge (e.g., a new
class is genuinely justified), the divergence MUST be noted in the spec.

## Constraints

- **Python target**: 3.9+ (uses `statistics.median`, `from __future__ import annotations` not required).
- **Module layout**: one concept per file under `src/`. Each module is a flat `.py`
  file, importable as `from src.<name> import <symbol>`.
- **No `__init__.py` mutation**: only add new symbols to `src/__init__.py` when the
  new module is the public surface; never re-export private helpers.
- **Determinism for randomness**: functions that use randomness (e.g., `gaussian_noise`)
  MUST accept an explicit `rng` parameter; the default `random` module is acceptable
  for utilities but tests MUST inject a seeded RNG.

## Quality Gates

A feature is "done" only when:
1. `pytest` passes 100% (zero failures, zero skips).
2. Every new public function has a docstring with `Args:`/`Returns:`/`Raises:`.
3. No new third-party dependency appears in `requirements*.txt` or `pyproject.toml`.
4. Style matches the existing `src/` modules — readable in a single screen, no helpers
   for one-shot use.
5. The feature's spec.md, plan.md, and tasks.md exist and are consistent (verified by
   `/speckit.analyze` before `/speckit.implement`).

## Governance

This Constitution supersedes ad-hoc style preferences. Amendments require:
1. A documented proposal naming the principle(s) affected.
2. Version bump per semver: MAJOR for redefinitions/removals, MINOR for new principle,
   PATCH for clarifications.
3. Migration note for any in-flight feature that depends on the old wording.

Compliance review: every `/speckit.plan` MUST include a Constitution Check section
verifying each principle. Reviews (`/speckit.analyze`) MUST flag any drift.

**Version**: 1.0.0 | **Ratified**: 2026-06-19 | **Last Amended**: 2026-06-19