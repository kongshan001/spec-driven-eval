# What I learned: meta observations

> After running the same feature through both SDD frameworks, here are the
> observations that don't fit neatly into a comparison table.

## 1. Both frameworks caught the same spec bug

The SC-001 off-by-one (3 timestamps + `max_calls=3` is at-limit, not
under-limit) was caught in **both** evals. Where:

- **Spec Kit**: during `quickstart.md` authoring (planning phase)
- **OpenSpec**: during test writing (red phase)

Both caught it **before any production code was written**. The point isn't
which caught it first — it's that **both frameworks force you to face the
boundary math** through different mechanisms:

- Spec Kit: hand-computing expected outputs in `quickstart.md`
- OpenSpec: writing tests with concrete expected values

If you weren't using either framework, you'd be writing code based on the
buggy spec and discovering the bug in code review (or worse, in production).
**That's the value of SDD**, framework-agnostic.

## 2. The "constitution" question is the deepest design choice

Spec Kit has a Constitution (5 principles in our case). OpenSpec doesn't
have an equivalent. This isn't an oversight — it's a different philosophy.

**Spec Kit's argument for a Constitution**: rules that apply to *every*
feature should be defined once, validated automatically, and referenced in
every plan. The Constitution Check table in plan.md is the load-bearing
mechanism.

**OpenSpec's argument against**: project rules are too context-dependent to
codify up-front. The proposal's "Impact" section forces you to think about
what's affected, but doesn't pretend to enumerate all the rules.

In practice, for **small libraries with stable style**: OpenSpec is right —
the rules are obvious from the existing code. For **large codebases with
many contributors and a regulatory environment**: Spec Kit is right — the
rules need to be explicit.

A reasonable middle ground: write a Constitution in OpenSpec-style projects
too, just don't ask the framework to enforce it. Keep it as a
team-onboarding document.

## 3. The "fluid vs rigid" tradeoff is real

OpenSpec's `openspec archive --yes` proceeds with **0/8 tasks complete**.
Spec Kit's `/speckit.implement` is bounded by tasks.md — if a task isn't
checked, the implementation step doesn't claim completion.

For **personal projects and small teams**: OpenSpec's fluid model is
ergonomic. You don't fight the framework.

For **teams with mixed skill levels**: Spec Kit's rigid model catches the
"skip step" mistakes. A junior developer who skips "run pytest to confirm
fail" is silently violating TDD; Spec Kit's tasks.md makes the skip visible.

The frameworks have **different failure modes**:
- OpenSpec fails when discipline is missing (the framework won't catch it)
- Spec Kit fails when the ceremony exceeds the work (the framework makes
  you write 8 artifacts for 23 lines of code)

## 4. The artifact volume is not the bottleneck

For both features evaluated (the 20-line `moving_average` and the 28-line
`rate_limit_check`):

- Spec Kit: 8 artifacts, 550-775 lines
- OpenSpec: 3 artifacts, 170-275 lines

**The artifact volume is 3x larger in Spec Kit, but the wall-clock time
to write them is only 20-30% longer.** This is because:

- Spec Kit's planning artifacts are longer per-artifact but each one is
  easier to write (freeform, you say what you want)
- OpenSpec's planning artifacts are shorter per-artifact but each one
  requires more structure (the `### Requirement` / `#### Scenario` format
  has overhead)

The "spec-kit is heavier" claim is true for **reading** the artifacts, not
**writing** them. If your reviewer is going to read 8 documents, that's
more reading time. If your reviewer is going to read 3, less.

## 5. The `quickstart.md` is the secret weapon

Both frameworks have a "validate the spec end-to-end" concept. In Spec Kit
it's `quickstart.md` (5 runnable Python snippets). In OpenSpec it's the
test suite.

For a **planning artifact** perspective, `quickstart.md` is the better tool
because it catches spec bugs **before** tests are written. The boundary
math errors I made in both evals were caught by `quickstart.md` (spec-kit)
and by tests (OpenSpec), but the former is cheaper to fix (no test code
to update).

**Recommendation**: even if you use OpenSpec, write a `quickstart.md`-style
document for any non-trivial feature. Run through the golden path by hand.
Catch the boundary errors before you write the test code.

## 6. The "no archive" gap in spec-kit is a real omission

After running both workflows:

- **OpenSpec** has `openspec/changes/archive/` (historical record of every
  shipped change) AND `openspec/specs/` (current source of truth). Two
  directories, two purposes, both maintained.
- **Spec Kit** has only `specs/001-name/`, `specs/002-name/`, etc. After
  shipping, the change lives in `specs/001-name/` forever. There's no
  "this is the current spec" directory.

For a **project with 50 features**:
- OpenSpec: `openspec/specs/` has 50 spec files (the current state) +
  `openspec/changes/archive/` has 50 archived change folders.
- Spec Kit: `specs/001-...` through `specs/050-...`, no way to distinguish
  "current" from "historical."

The OpenSpec model scales better. The Spec Kit model is simpler. Pick based
on your project size and review habits.

## 7. The decision log is the most valuable artifact for both

Both frameworks' equivalents (spec-kit's `research.md`, open-spec's
proposal's "What Changes" + "Impact") capture the **why behind the
decisions**. This is the artifact that survives 6 months of context loss.

In our case, the decision log said:
- "Why not `bisect`?" → "Linear search is O(n) where n is bounded by
  max_calls; the optimization is unnecessary."
- "Why `time.monotonic()`?" → "Standard for measuring elapsed time; not
  affected by wall-clock adjustments."
- "Why not class-based?" → "Pure function matches Constitution Principle V
  (Style Consistency)."

When someone reads the code 6 months from now and asks "why didn't they
just use numpy / a class / a deque?", the answer is right there.

**For long-lived projects, prioritize the decision log over the spec
itself.** The spec captures what the code does; the decision log captures
why it's shaped that way. Code is read more often than specs are updated.

## 8. What's still missing from both

Neither framework has:
- **Cross-project consistency checks** (e.g., "this PR's spec contradicts
  a spec in another repo")
- **Spec linting rules** (e.g., "this scenario doesn't have a THEN clause")
- **Auto-update of specs when code changes** (would require language-aware
  tooling that neither framework has)
- **CI integration for spec validation** (both have CLI tools; neither
  ships a turnkey GitHub Action or GitLab CI integration)

These are all "next steps" for both projects. The OpenSpec community has
a "superpowers-bridge" project that attempts one of these (cross-framework
integration); the spec-kit community has the `extensions/` directory.

## 9. The most important sentence in either README

For **Spec Kit** (github/spec-kit):
> "Spec-Driven Development flips the script... specifications become
> executable, directly generating working implementations rather than
> just guiding them."

For **OpenSpec** (Fission-AI/OpenSpec):
> "Our philosophy: fluid not rigid, iterative not waterfall, easy not
> complex, built for brownfield not just greenfield."

These two sentences capture the frameworks' worldviews. Spec Kit wants
rigor; OpenSpec wants flow. Both work; pick the one that matches your
team's culture.

## 10. What I'd recommend to a team evaluating both

1. **Start with OpenSpec** for a 2-week pilot on a small-to-medium feature.
   The lighter footprint means less buy-in cost.
2. **Run Spec Kit** for the same feature. Compare the artifacts. Where
   did each framework's discipline pay off? Where was it overhead?
3. **Pick based on team style**, not framework features:
   - If your team already writes detailed specs and reviews them carefully,
     Spec Kit's rigor is a fit.
   - If your team prefers "let's just write the code" with light documentation,
     OpenSpec's fluidity is a fit.
4. **Don't switch frameworks mid-project.** Both work better when the
   whole team uses the same one.

The wrong question is "which framework is better?" The right question is
"which workflow matches how my team actually works?"