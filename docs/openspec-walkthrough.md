# Walkthrough: OpenSpec side

How the `rate_limit_check` feature was built under **Fission-AI/OpenSpec v1.4.1**.

## 0. Setup

```bash
# Install CLI (one-time, requires Node.js 20.19+)
npm install -g @fission-ai/openspec@latest

# Initialize project
cd /tmp/eval-os
openspec init --tools claude
```

`openspec init` creates:
- `.claude/commands/opsx/` (5 slash command definitions)
- `.claude/skills/openspec-*` (5 skill files)

Note: OpenSpec does **not** create a Constitution-equivalent file. There's no
`.openspec/constitution.md` or similar. Project-wide rules must live elsewhere
(in your head, in CLAUDE.md, or in a custom extension).

## 1. New change (`openspec/changes/add-rate-limit-check/`)

```bash
openspec new change add-rate-limit-check \
  --description "Add rate_limit_check sliding-window rate limiter utility"
```

This creates:
- `.openspec.yaml` (schema + timestamp)
- `README.md` (just the description)

No proposal.md, no spec, no tasks. Those come next.

## 2. Status and instructions

```bash
openspec status --change add-rate-limit-check --json
```

Returns the artifact paths and the dependency graph. For the `spec-driven`
schema:
- `proposal` (root) — no deps, unlocks `design` and `specs`
- `specs` (root) — no deps, unlocks `tasks`
- `design` (root) — **optional** ("create only if any apply")
- `tasks` (root) — depends on `specs` AND `design` (even if design is "ready" not "done")

For this trivial feature, design doesn't apply (no architectural decisions
worth a separate doc), but the dependency graph still requires it to be
"ready" before `tasks` can be considered complete. **Validation accepts
missing design.**

## 3. Proposal (`proposal.md`)

Wrote from `shared/RAW_SPEC.md`. Sections:
- **Why** — 1 paragraph on motivation
- **What Changes** — bullet list of code/API changes
- **Capabilities** — new capability `rate-limit-check`, no modified capabilities
- **Impact** — code, APIs, dependencies, performance, docs

26 lines. **About 1/4 the size of the spec-kit spec.md** (118 lines) for the
same information. OpenSpec's proposal is structured but not redundant.

## 4. Spec (`specs/rate-limit-check/spec.md`)

OpenSpec's spec format is more structured than spec-kit's:

```markdown
### Requirement: Window-size and limit validation
rate_limit_check MUST validate its arguments...

#### Scenario: max_calls below 1 is rejected
- **WHEN** the caller invokes rate_limit_check([], 0, 1.0, now=0.0)
- **THEN** the function raises ValueError with a message containing "max_calls"
```

8 requirements, 14 scenarios. 105 lines (vs 118 in spec-kit spec.md).

**Key difference from spec-kit**: each requirement is a `### Requirement:`
block with one or more `#### Scenario:` sub-blocks. The format is
**machine-parseable** — `openspec validate` can structurally check that
every requirement has at least one scenario, every scenario uses WHEN/THEN,
etc.

## 5. Tasks (`tasks.md`)

3 numbered groups, no phase hierarchy:

```markdown
## 1. Tests (TDD — write first, confirm fail)
- [ ] 1.1 Create tests/test_rate_limit.py...
- [ ] 1.2 Run pytest, confirm FAIL

## 2. Implementation
- [ ] 2.1 Create src/rate_limit.py...
- [ ] 2.2 Run pytest, confirm PASS
- [ ] 2.3 Verify SC-001 from fresh interpreter

## 3. Validation
- [ ] 3.1 Run full test suite
- [ ] 3.2 Run openspec validate
- [ ] 3.3 Run openspec archive
```

8 tasks. Notably, the strict "T003 (write) → T004 (fail) → T005 (implement) →
T006 (pass)" ordering from spec-kit is **not enforced**. The tasks are a
checklist; the AI agent (or human) is trusted to follow TDD.

## 6. Implementation (TDD)

Same as the spec-kit side:
- Wrote `tests/test_rate_limit.py` (identical to spec-kit-side, 28 cases)
- Ran `pytest`, confirmed `ModuleNotFoundError`
- Wrote `src/rate_limit.py` (identical to spec-kit-side, 23 lines)
- Ran `pytest`, 28 passed

## 7. Validate

```bash
openspec validate add-rate-limit-check
```

Output: `Change 'add-rate-limit-check' is valid`. Note that this is
**informational** — even with `design.md` missing, validation passes.

## 8. Archive

```bash
openspec archive add-rate-limit-check -y
```

Output:
```
Task status: 0/8 tasks
Warning: 8 incomplete task(s) found. Continuing due to --yes flag.
Specs to update:
  rate-limit-check: create
Applying changes to openspec/specs/rate-limit-check/spec.md:
  + 8 added
Totals: + 8, ~ 0, - 0, → 0
Specs updated successfully.
Change 'add-rate-limit-check' archived as '2026-06-19-add-rate-limit-check'.
```

**The warning is interesting**: 0/8 tasks were marked done in tasks.md, but
the archive proceeded because of `--yes`. This is the "fluid not rigid"
philosophy in action — the framework doesn't enforce task completion.

After archive:
- The change moves to `openspec/changes/archive/2026-06-19-add-rate-limit-check/`
- The spec is **promoted** to `openspec/specs/rate-limit-check/spec.md` as
  the new source of truth
- The `openspec/specs/` directory now contains the merged state of all
  archived changes (currently: just this one)

## What OpenSpec got right

- **Lighter planning artifacts** (174 lines vs 553 for spec-kit, ~31%)
- **Structured spec format** that `validate` can parse and check
- **First-class archive** that promotes change specs to source-of-truth specs
- **"Change" is a first-class concept** — easy to reason about "what
  changes does this PR introduce?"

## What OpenSpec got wrong (for this feature)

- **No Constitution equivalent** — project-wide rules must be defined elsewhere
- **`openspec archive` proceeds with 0/8 tasks done** (with `--yes`) — for
  teams that want enforced discipline, this is a gap
- **Less guidance on edge cases** — the spec format encourages WHEN/THEN
  scenarios but doesn't prompt for boundary math like spec-kit's `quickstart.md`
  does. The SC-001 bug in spec-kit's quickstart was caught by OpenSpec in
  test writing — later in the workflow, but still pre-implementation.

## Where the spec bug was caught

Same SC-001 off-by-one bug. In OpenSpec, the bug was caught when the test
`test_sc001_under_limit_allowed` was written and run. The test asserted the
original (wrong) expected value and failed:

```
E        AssertionError: assert (False, [1.0, 2.0, 3.0]) == (True, [1.0, 2.0, 3.0, 4.0])
```

The fix: update the test (and the spec's `#### Scenario: Golden path`) to
use `max_calls=4`. Same correction as in the spec-kit side.

**Compare to spec-kit** where the bug was caught in `quickstart.md` (a
planning artifact, before any tests). OpenSpec catches it in the test
phase, slightly later in the workflow.

## Time invested (approximate)

- Setup: 10s (`openspec init`)
- Proposal: ~1 min
- Spec: ~2 min
- Tasks: ~1 min
- Implementation + tests: ~3 min
- Validate + archive: ~30s
- **Total: ~8 min from zero to 28 passing tests + archived change**

Slightly faster than spec-kit's ~10 min, mostly because the planning
artifacts are smaller.