# Spec-Driven Development: Real Evaluation

> A real-world comparison of two SDD frameworks — **GitHub Spec Kit** (v0.11.2) and
> **Fission-AI OpenSpec** (v1.4.1) — by implementing the **same feature** end-to-end
> under each.

## What this is

A `rate_limit_check` sliding-window rate limiter, built twice — once with each
framework — using **identical source code and tests** to isolate the planning
artifacts and workflow as the only variables.

The goal: honest evidence of what each framework asks of you, what it gives back,
and which scenarios favor which.

## What's in this repo

```
spec-driven-eval/
├── README.md                          ← you are here
├── LICENSE                            ← MIT
├── shared/
│   ├── RAW_SPEC.md                    ← the source-of-truth feature spec
│   ├── implementation.py              ← the SAME code in both projects (28 lines)
│   └── test_suite.py                  ← the SAME tests in both projects (28 cases)
├── spec-kit-side/                     ← github/spec-kit workflow artifacts
│   ├── .specify/memory/constitution.md
│   ├── .specify/feature.json
│   ├── specs/001-rate-limit-check/
│   │   ├── spec.md           ← 7 FRs, 5 SCs, 8 edge cases
│   │   ├── plan.md           ← Tech Context + Constitution Check
│   │   ├── research.md       ← 5 design decisions with rejected alternatives
│   │   ├── data-model.md     ← parameter / return / error schema
│   │   ├── quickstart.md     ← end-to-end validation guide
│   │   ├── tasks.md          ← 10 tasks across 4 phases (TDD-ordered)
│   │   └── checklists/requirements.md
│   ├── src/rate_limit.py
│   └── tests/test_rate_limit.py
├── openspec-side/                     ← Fission-AI/OpenSpec workflow artifacts
│   ├── openspec/
│   │   ├── specs/rate-limit-check/spec.md   ← promoted source of truth
│   │   └── changes/archive/2026-06-19-add-rate-limit-check/
│   │       ├── proposal.md         ← Why / What Changes / Capabilities / Impact
│   │       ├── specs/rate-limit-check/spec.md
│   │       └── tasks.md            ← 8 tasks across 3 numbered groups
│   ├── src/rate_limit.py
│   └── tests/test_rate_limit.py
├── docs/
│   ├── comparison.md                  ← the full side-by-side analysis
│   ├── spec-kit-walkthrough.md        ← step-by-step
│   ├── openspec-walkthrough.md        ← step-by-step
│   └── what-i-learned.md              ← meta observations
├── graphify-evaluation/               ← knowledge graph tool evaluation
│   ├── README.md                      ← overview
│   ├── small-corpus/                  ← 9-doc synthetic evaluation
│   └── real-corpus/                   ← 40-file demo1 stress test
└── .github/workflows/ci.yml
```

## The feature

```python
def rate_limit_check(
    timestamps: list[float],   # past call timestamps (monotonic clock, sorted)
    max_calls: int,            # max allowed within the window
    window_seconds: float,     # window size
    now: float | None = None,  # current time (defaults to time.monotonic())
) -> tuple[bool, list[float]]: # (allowed, updated_timestamps)
```

Sliding-window rate limiter. Pure function. Stdlib only. ~28 lines.

Why this feature:
- **Real**: HTTP clients, message queues, and API rate-limiting use this pattern.
- **Substantial enough**: 4 parameters, 2 return values, 2 validation paths,
  8 edge cases (boundary, clock anomaly, immutability, etc.).
- **Has design decisions**: linear search vs `bisect`, inclusive vs exclusive
  boundary, `time.monotonic` vs `time.time`, validation order.
- **Reuses existing project context**: same style as `utils.median_filter`.

## Headline comparison

| Metric | Spec Kit | OpenSpec | Notes |
|--------|----------|----------|-------|
| **Planning artifacts (active)** | 7 files (~530 lines) | 3 files (~210 lines) | OpenSpec ~40% the volume |
| **Slash commands** | 11 | 5 | Spec Kit has more specialized gates |
| **Constitution** | Required upfront | None | OpenSpec doesn't have this concept |
| **Strict TDD ordering** | Enforced by tasks.md | Soft (tasks are just a checklist) | |
| **First-class archive** | No (specs live forever) | Yes (`openspec archive` step) | OpenSpec's lifecycle model is cleaner |
| **Spec format** | FR-001 / SC-001 freeform | `### Requirement` + `#### Scenario` (RFC-2119-ish) | OpenSpec is parseable |
| **Validation** | Constitution Check + checklists | `openspec validate` (informational) | Spec Kit gates, OpenSpec nudges |
| **Spec errors caught** | 1 (SC-001 had off-by-one) | 0 | Both caught it in their own way (see walkthroughs) |
| **Time to set up framework** | ~30s (`specify init`) | ~10s (`openspec init`) | Both fast |
| **Time to write planning artifacts** | ~5 min | ~3 min | OpenSpec is lighter per-artifact |
| **Time to implement + pass tests** | ~3 min | ~3 min | Same code, same tests |

**Same code, same tests, same outcome. The difference is in the planning discipline each framework demands.**

## Reproducing the eval

```bash
# Spec Kit side
cd spec-kit-side
pip install pytest
pytest tests/ -v                                  # 28 passed

# OpenSpec side
cd ../openspec-side
pip install pytest
pytest tests/ -v                                  # 28 passed
```

Both projects have the **exact same** `src/rate_limit.py` and `tests/test_rate_limit.py`
files. The only difference is the planning artifacts surrounding them.

## Reading order for the curious

1. **[`shared/RAW_SPEC.md`](shared/RAW_SPEC.md)** — the source-of-truth feature description
2. **[`shared/implementation.py`](shared/implementation.py)** — the final code (28 lines)
3. **[`docs/spec-kit-walkthrough.md`](docs/spec-kit-walkthrough.md)** — how Spec Kit handled it
4. **[`docs/openspec-walkthrough.md`](docs/openspec-walkthrough.md)** — how OpenSpec handled it
5. **[`docs/comparison.md`](docs/comparison.md)** — the full side-by-side analysis
6. **[`docs/what-i-learned.md`](docs/what-i-learned.md)** — meta observations

## When to choose which

**Use Spec Kit when:**
- You have **multi-week features** where phase decomposition earns its keep
- You want **constitution-style guardrails** that fire automatically
- You're in a **regulated domain** (audit trail required)
- You prefer **rigorous TDD with enforced ordering**
- You want **integration with the GitHub ecosystem**

**Use OpenSpec when:**
- You have **frequent small-to-medium features** (the change-centric model fits)
- You prefer **fluid / iterative** workflows over rigid phase gates
- You want **first-class archive** (changes get promoted to specs, archived for history)
- You want **machine-parseable specs** (the WHEN/THEN format is structured)
- You're in **brownfield** where change-impact descriptions > constitution rules

**Use both when:** you want constitution guardrails AND archive lifecycle.
This is technically possible but requires custom integration — neither ships a bridge.

## License

MIT — see [LICENSE](LICENSE).