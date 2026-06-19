# Comparison: Spec Kit vs OpenSpec on a real feature

> Detailed analysis of running the same `rate_limit_check` feature through both
> SDD workflows end-to-end. The implementation and tests are byte-identical —
> the only variable is the planning workflow.

## TL;DR

For a **substantive but small** Python utility (~28 lines, 28 tests, 4 parameters,
8 edge cases):

- **Spec Kit** produces 7 planning artifacts totaling ~530 lines. The Constitution
  is a first-class input. Phase ordering is strict.
- **OpenSpec** produces 3 planning artifacts totaling ~210 lines. No constitution
  concept. Phase ordering is "create the artifacts, then implement."
- **Both caught the same spec bug** (SC-001 off-by-one) — Spec Kit caught it
  during `quickstart.md` authoring, OpenSpec caught it during test writing.
  Both produced identical fixes.

The differences that matter are not the artifacts themselves but **the questions
each framework forces you to answer**.

## Detailed comparison

### 1. Setup time and friction

| Step | Spec Kit | OpenSpec |
|------|----------|----------|
| Install | `uv tool install specify-cli --from git+...` | `npm install -g @fission-ai/openspec@latest` |
| Init | `specify init . --integration claude` (≈30s) | `openspec init --tools claude` (≈10s) |
| Prereqs | Python 3.11+, uv, git (for from-git install) | Node.js 20.19+ |

OpenSpec init is faster because it doesn't have to set up a Constitution file
(Spec Kit copies a template that you'll overwrite). For teams standardizing on
one ecosystem (Python vs Node), this is a wash.

### 2. Planning artifact footprint

For this feature:

```
Spec Kit (spec-kit-side/specs/001-rate-limit-check/):
  spec.md                   118 lines
  plan.md                    70 lines
  research.md                80 lines
  data-model.md              47 lines
  quickstart.md              72 lines
  tasks.md                  143 lines
  checklists/requirements.md 23 lines
  .specify/memory/constitution.md  75 lines  (project-wide)
                           ─────
                            628 lines total
                            (628 - 75 = 553 for THIS feature)

OpenSpec (openspec-side/openspec/):
  proposal.md                26 lines
  specs/rate-limit-check/spec.md 105 lines
  tasks.md                   43 lines
                           ─────
                            174 lines (active artifacts)
                           ─────
                            217 lines (incl. archive snapshot)
```

**OpenSpec is ~31% the artifact volume for this feature.** For a 20-line feature
(prior eval), it was ~36%. The ratio holds.

### 3. What each framework forces you to think about

**Spec Kit forces:**

- **Constitution** — what are the project's non-negotiable rules? (5 principles
  in this case: pure-fn, documented contracts, TDD, stdlib, style)
- **Plan with Constitution Check** — every plan has a table mapping each
  principle to evidence. If you can't cite evidence, the principle isn't being
  followed.
- **Quality checklist** (`checklists/requirements.md`) — 14 explicit items
  about spec completeness, content quality, feature readiness.
- **TDD ordering in tasks.md** — T003 (write tests) → T004 (run, confirm fail)
  → T005 (implement) → T006 (run, confirm pass). Skipping T004 removes the
  red-phase signal.
- **Quickstart as a spec validator** — the end-to-end exercise catches
  boundary math errors.

**OpenSpec forces:**

- **Why / What Changes / Capabilities** — the proposal's structure forces you
  to articulate the motivation and the new capability's identity (kebab-case
  name).
- **Impact** — what existing code/APIs/dependencies are affected? Forces
  brownfield thinking.
- **Specs as requirement blocks** — `### Requirement: <name>` + `#### Scenario:
  <name>` with `WHEN`/`THEN`. The structure is machine-parseable.
- **Tasks as numbered groups** — `## 1. Setup`, `## 2. Core`, etc. Simpler
  than Spec Kit's 4-phase structure.

**What neither forces but you should do anyway:**
- A decision log (Spec Kit's `research.md` does this well; OpenSpec lacks
  a dedicated equivalent)
- Edge-case enumeration (both handle this via their respective spec formats)

### 4. Workflow shape

**Spec Kit** is a **linear pipeline with quality gates**:
```
init → constitution → specify → (clarify) → plan → tasks → (analyze) → implement → (converge)
```
Each step produces one or more artifacts. The `tasks.md` produced by
`/speckit.tasks` is the consumption contract for `/speckit.implement`.

**OpenSpec** is a **change-centric cycle**:
```
init → propose (3-4 artifacts) → apply (implement per tasks) → archive (promote spec, archive change)
```
Each "change" is self-contained. `archive` is a first-class step that moves
the change to `archive/` and promotes its spec to `openspec/specs/` as the
new source of truth.

### 5. Where the spec bug was caught

Both frameworks caught the **same bug** (SC-001 had `max_calls=3` with 3
existing timestamps, which is at-limit not under-limit). Where they caught it:

**Spec Kit**: during `quickstart.md` authoring. The "run the golden path"
exercise required hand-computing the expected output, which revealed the
off-by-one. Fix: changed `max_calls=3` → `max_calls=4` in the spec.

**OpenSpec**: during test writing. The test `test_sc001_under_limit_allowed`
asserted the original (wrong) expected value and failed at red phase. Fix:
corrected the test, then updated the spec's `#### Scenario: Golden path`.

Both frameworks' defenses are:
- Spec Kit: quickstart as end-to-end validator
- OpenSpec: tests-as-spec-validation (you must write them, and they must pass)

**The question is which catches the bug earlier.** Spec Kit catches it during
plan phase (before any code). OpenSpec catches it during test phase (still
before any code, but later). For a more complex feature where the bug is in
a non-obvious interaction, Spec Kit's earlier catch wins.

### 6. Validation behavior

| Aspect | Spec Kit | OpenSpec |
|--------|----------|----------|
| Validation tool | `speckit.analyze` + checklists | `openspec validate` |
| Granularity | Per-artifact + cross-artifact | Per-change (proposal + specs + tasks together) |
| Blocking? | No — informational | No — `openspec validate` reports valid even with warnings |
| What it checks | Constitution compliance, cross-artifact consistency | Spec format (WHEN/THEN), task checkboxes |

Neither framework's validator is a hard gate in the way, say, a TypeScript
compiler is. Both are "lint" tools for the planning artifacts.

### 7. Archive / lifecycle

**Spec Kit** has no archive concept. Specs live in `specs/<NNN>-<name>/`
indefinitely. There's no promotion of a change's spec to a "main spec" — the
change IS the spec.

**OpenSpec** has `openspec archive`:
```
openspec/changes/add-rate-limit-check/        ← during work
openspec/changes/archive/2026-06-19-add-rate-limit-check/  ← after archive
openspec/specs/rate-limit-check/spec.md       ← promoted to source of truth
```

This separation is **structurally important** for long-running projects:
- The `archive/` directory is a historical record of every shipped change
- The `openspec/specs/` directory is the current state of the system's spec
- The change's spec is a delta; the promoted spec is the merged state

In Spec Kit, the equivalent would require manually diffing each archived
change against the current spec. There's no tooling for this.

### 8. Test results

| Project | Tests | Result |
|---------|-------|--------|
| `spec-kit-side` | 28 | All passed |
| `openspec-side` | 28 | All passed |
| **Same code, same tests** | — | **Same outcome** |

The implementation is byte-identical. The test suite is byte-identical. Both
projects are runnable with `pip install pytest && pytest tests/ -v`.

## Quantitative comparison

| Metric | Spec Kit | OpenSpec | Δ |
|--------|----------|----------|---|
| Setup commands | 1 (`specify init`) | 1 (`openspec init`) | 0 |
| Planning artifacts (active) | 7 | 3 | +4 |
| Total artifact lines | 553 | 174 | +379 |
| Slash commands available | 11 | 5 | +6 |
| Spec format checkable by machine? | No (freeform FR-001) | Yes (RFC-2119-ish) | OpenSpec wins |
| Constitution enforced? | Yes (auto-check in plan) | N/A (no concept) | Spec Kit wins |
| First-class archive? | No | Yes | OpenSpec wins |
| Spec bugs caught pre-implementation | 1 (in quickstart) | 1 (in test) | Tie |
| Time to green tests | ~10 min | ~10 min | Tie |

## Qualitative comparison

**Spec Kit feels like:**
- A regulated-industry workflow (think: pharma, finance)
- Strong opinions about phase ordering
- "Tell me the rules, then I'll enforce them"
- A mentor that stops you from skipping steps

**OpenSpec feels like:**
- A startup-friendly workflow
- Lightweight, iterative
- "Here's the shape, fill it in however"
- A collaborator that nudges you toward good practices

Neither is "better" — they optimize for different values.

## My recommendation

For **this specific feature** (`rate_limit_check`, 28 lines, 28 tests, 1 user
story, 1 developer):

**OpenSpec is the better fit.** The spec-kit overhead is real for features this
small. The Constitution's "Style Consistency" principle did catch one decision
(T011 deferral in the prior eval) but didn't add value here.

For a **production-grade feature** (multi-week, multiple stakeholders,
external API, audit trail):

**Spec Kit is the better fit.** The Constitution captures non-negotiables;
the phase decomposition prevents premature coding; the quality checklist
enforces completeness.

For **mid-sized features** (this case, ~100-200 lines, 2-3 user stories):
**It's a wash.** Pick based on team style and ecosystem (Python ↔ Spec Kit
vs polyglot ↔ OpenSpec).

## Sidebar: my pet peeves

**Spec Kit's biggest annoyance**: 11 slash commands is too many. Most features
use 4-5 of them; the rest (`clarify`, `analyze`, `checklist`, `converge`,
`taskstoissues`, `agent-context-update`) are situational. A newcomer has to
read 11 docstrings to know which to use.

**OpenSpec's biggest annoyance**: `openspec archive --yes` proceeds even when
**0/8 tasks are completed**. This was observed in both evals. For teams that
need enforced discipline, this is a gap.

Both are addressable by extensions. Spec Kit's Constitution is the model —
OpenSpec could add a similar "enforce task completion before archive" gate
via its extension system.