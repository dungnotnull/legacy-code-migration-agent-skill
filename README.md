# legacy-code-migration

> A research-first, evidence-driven agent skill that plans and de-risks the
> migration of legacy **COBOL / Fortran** systems to modern **Go / Rust**, with
> behavior-preserving strategies and rigorous equivalence verification.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Tests: 36 passing](https://img.shields.io/badge/tests-36%20passing-brightgreen.svg)](#testing)
[![Phase: 0-5 complete](https://img.shields.io/badge/phases-0--5%20complete-success.svg)](#project-status)
[![Python: 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](#requirements)
[![No network needed to test](https://img.shields.io/badge/tests-offline-lightgrey.svg)](#testing)

---

## Table of contents

1. [Overview](#overview)
2. [Why this skill exists](#why-this-skill-exists)
3. [What it produces](#what-it-produces)
4. [How it works - the gated pipeline](#how-it-works---the-gated-pipeline)
5. [Evaluation frameworks](#evaluation-frameworks)
6. [Scoring dimensions and weights](#scoring-dimensions-and-weights)
7. [Sub-skills](#sub-skills)
8. [The knowledge brain](#the-knowledge-brain)
9. [Repository layout](#repository-layout)
10. [Requirements](#requirements)
11. [Quick start](#quick-start)
12. [Running the knowledge pipeline](#running-the-knowledge-pipeline)
13. [Testing](#testing)
14. [Test scenarios](#test-scenarios)
15. [Cross-skill reuse (cluster integration)](#cross-skill-reuse-cluster-integration)
16. [Quality gates](#quality-gates)
17. [Design decisions](#design-decisions)
18. [Graceful degradation](#graceful-degradation)
19. [Project status](#project-status)
20. [License](#license)

---

## Overview

`legacy-code-migration` is a **skill** (a reusable, documented agent capability)
in the **Software, Code & Infra** cluster. Given a legacy codebase and a target
language, it runs a strict, multi-stage, gated analysis and returns a scored
report plus a prioritized, rollback-bearing migration roadmap.

It is **research-first**: no scored claim is emitted without a citation or an
explicit, stated assumption. It is **framework-grounded**: scoring uses only
named, world-renowned frameworks. It **challenges itself**: a devil's-advocate
review stress-tests the weakest assumptions before any output is presented.

> Recommendations are evidence-based decision-support; validate against your
> specific context before acting.

## Why this skill exists

Migrating COBOL and Fortran systems silently changes business logic more often
than not. The classic failure modes are:

- Mapping `COMP-3` packed decimal to `float64` -> silent rounding drift in money.
- Translating raw `GOTO` / `ALTER` -> control-flow divergence that no test catches.
- A big-bang rewrite of a financial core with no behavior oracle -> unbounded risk.
- "Modernize it all now" pressure -> skipping the characterization step that
  would have caught a divergence in production.

This skill exists to make those failure modes **unrepresentable in the output**:
every migration step is gated, every score traces to evidence, and every cutover
has a concrete rollback.

## What it produces

A professional report with seven sections:

1. **Summary & headline** - composite score, confidence, chosen strategy.
2. **Dimension scores** - each with a one-line rationale and a citation or
   `ASSUMPTION:` note.
3. **Findings** - strengths, gaps, risks.
4. **Prioritized roadmap** - an impact x effort table; each item with an entry
   gate, an exit gate, and a rollback path.
5. **Sources & assumptions** - citation list with evidence tier; explicit
   assumptions.
6. **Devil's advocate** - the challenges raised and the adjustments made.
7. **Disclaimer**.

## How it works - the gated pipeline

No stage runs until its predecessor's quality gate passes. No output bypasses
the gates.

```
User input
   |
   v
[1 Intake]      sub-codebase-intake          -> profile (+ clarifying questions)
   |  (gate A: intake complete)
   v
[2 Evidence]    SECOND-KNOWLEDGE-BRAIN.md    -> refreshed facts / degraded-mode flag
   |            (+ WebSearch / WebFetch when available)
   v
[3 Gate]        requirement validation       -> go / halt-and-ask
   |  (gate B: requirements sufficient)
   v
[4 Score]       sub-strategy-selector        -> scores + sequencing
   |            (pre-scan via sub-semantic-gap-mapper)
   v
[4b Map]        sub-semantic-gap-mapper      -> construct hazards
   v
[4c Verify]     sub-equivalence-verification -> oracle plan + gate_status
   v
[5 Challenge]   devil's-advocate review      -> challenges + adjustments
   |  (gate C: objections addressed)
   v
[6 Synthesize]  sub-migration-roadmap        -> final report + roadmap
   |  (gate D: roadmap quality gate)
   v
Output (only if all gates pass)
```

| Gate | Stage | Pass condition | On fail |
|------|-------|----------------|---------|
| A | after Intake | every required field populated or in clarifying questions | ask targeted questions, re-run intake |
| B | requirement validation | inputs sufficient; no red-flag block | halt; route out for missing input |
| C | devil's advocate | challenges raised AND addressed/adjusted | re-run challenge until addressed |
| D | roadmap | no migration item lacks exit gate + rollback; sorted; sources tiered | re-synthesize |

## Evaluation frameworks

These are the only frameworks the skill scores against. Each maps to a scoring
dimension.

- **Strangler Fig pattern (Fowler)** - incremental replacement with per-step
  rollback. -> Incremental delivery, Strategy fit.
  https://martinfowler.com/bliki/StranglerFigApplication.html
- **Characterization / golden-master testing (Feathers)** - capture legacy
  behavior as an immutable reference and diff new implementations against it.
  -> Test coverage / verifiability, Behavior-preservation risk.
- **Refactoring & design patterns (GoF)** - refactor hazards (e.g. GOTO) to
  structured control flow *before* translation. -> Maintainability gain.
- **Semantic-gap analysis (numeric/decimal, control flow)** - mapping
  COMP-3 / EBCDIC / GOTO / COMMON to safe modern equivalents.
  -> Behavior-preservation risk.
- **Risk-based migration sequencing (IEEE Software / ICSME)** - prioritize and
  migrate risk-ascending. -> Dependency/coupling risk, Strategy fit.

## Scoring dimensions and weights

The composite is a transparent weighted sum. Weights are disclosed in every
report and bias toward the two failure modes that cause silent business-logic
drift: behavior preservation and verifiability.

| Dimension | Weight |
|-----------|--------|
| Behavior-preservation risk | 0.25 |
| Strategy fit | 0.20 |
| Test coverage / verifiability | 0.20 |
| Incremental delivery | 0.15 |
| Dependency / coupling risk | 0.10 |
| Maintainability gain | 0.10 |

Composite = weighted sum, on a 0-100 scale. Confidence is `high` only when
characterization + golden-master are specified and `gate_status == pass`;
`low` when any dimension cites only `ASSUMPTION:` with no supporting oracle.

## Sub-skills

Five sub-skills, each a self-contained spec with Purpose, Inputs, Procedure, a
structured JSON output schema, an explicit Quality Gate checklist, and
References.

| Sub-skill | Owns |
|-----------|------|
| `sub-codebase-intake` | The structured profile - the single source of truth. No silent defaults. |
| `sub-strategy-selector` | The scoring engine - rewrite / transpile / strangler + per-module sequencing. |
| `sub-semantic-gap-mapper` | The construct catalog - COBOL/Fortran hazards to target idioms + severity. |
| `sub-equivalence-verification` | The behavior oracle - golden master / differential / property + tolerances. |
| `sub-migration-roadmap` | The output contract - phased, gated, rollback-bearing roadmap. |

Example gap mapping (full catalogs in `skills/sub-semantic-gap-mapper.md`):

| Construct | Hazard | Target idiom | Severity |
|-----------|--------|--------------|---------|
| COBOL `COMP-3` packed decimal | rounding/truncation drift | `rust_decimal` / Go `shopspring/decimal` | critical |
| COBOL `GOTO` / `ALTER` | unstructured / mutated jumps | restructure to structured control flow first | high |
| COBOL `EBCDIC` data | byte-level charset divergence | explicit transcoding, record codepage | critical |
| Fortran `COMMON` / `EQUIVALENCE` | implicit aliasing / type-punning | explicit structs / tagged unions | high |
| Fortran column-major arrays | indexing-order divergence | preserve indexing convention explicitly | high |

## The knowledge brain

`SECOND-KNOWLEDGE-BRAIN.md` is a self-improving domain knowledge base grown by
`tools/knowledge_updater.py`. It is **append-only**: existing entries are never
deleted. New entries are de-duplicated by a 16-char URL/DOI hash embedded as an
HTML comment and appended atomically (temp file + `os.replace`) under an
advisory lockfile.

The brain is seeded with core frameworks, authoritative data sources, a
self-update protocol, and five foundational dated/hashed references.

## Repository layout

```
legacy-code-migration/
+- CLAUDE.md                              skill definition, persona, harness summary
+- PROJECT-detail.md                      full technical spec
+- PROJECT-DEVELOPMENT-PHASE-TRACKING.md  phase status (all phases complete)
+- SECOND-KNOWLEDGE-BRAIN.md              living domain knowledge base
+- README.md                              this file
+- LICENSE                                MIT
+- .gitignore
+- skills/
|   +- main.md                            harness flow, gates, scoring rubric
|   +- sub-codebase-intake.md
|   +- sub-strategy-selector.md
|   +- sub-semantic-gap-mapper.md
|   +- sub-equivalence-verification.md
|   +- sub-migration-roadmap.md
|   +- shared-interfaces.md               cross-skill reuse interfaces
+- tools/
|   +- knowledge_updater.py              ArXiv Atom API + optional crawl4ai pipeline
|   +- requirements.txt
|   +- README.md
+- tests/
    +- test-scenarios.md                  12 scenarios (5 canonical + 7 adversarial)
    +- test_skill_structure.py            structural contract tests
    +- test_knowledge_updater.py          offline pipeline unit tests
    +- README.md
```

## Requirements

- **Python 3.9+** for the knowledge pipeline and the test suite.
- The pipeline **core is standard-library only** (`urllib`, `xml.etree`,
  `argparse`, `hashlib`, `logging`). No dependency is required to run it.
- Optional extras (declared in `tools/requirements.txt`, all commented out):
  - `crawl4ai` - richer HTML extraction from authoritative domain sources.
  - `pytest` - to run the test suites.
- `WebSearch` / `WebFetch` - live evidence refresh (the skill degrades
  gracefully to the knowledge brain when unavailable).

## Quick start

Clone and inspect the skill files:

```bash
git clone https://github.com/dungnotnull/legacy-code-migration-agent-skill.git
cd legacy-code-migration-agent-skill
```

Validate the skill contract and the pipeline logic (fully offline):

```bash
python -m pip install pytest
python -m pytest tests/ -q
```

Expected:

```
....................................                                     [100%]
36 passed
```

Score new entries without writing anything (dry-run):

```bash
python tools/knowledge_updater.py --dry-run --no-crawl4ai
```

List the relevance keyword set used for scoring:

```bash
python tools/knowledge_updater.py --list-keywords
```

## Running the knowledge pipeline

`tools/knowledge_updater.py` grows `SECOND-KNOWLEDGE-BRAIN.md` with scored,
de-duplicated, date-stamped entries.

```bash
python tools/knowledge_updater.py                  # crawl and append
python tools/knowledge_updater.py --dry-run         # score and print; do not write
python tools/knowledge_updater.py --max-entries 20  # cap kept entries
python tools/knowledge_updater.py --since-days 730   # only ArXiv items within N days
python tools/knowledge_updater.py --no-crawl4ai      # ArXiv only (skip HTML sources)
python tools/knowledge_updater.py --min-relevance 0.1
python tools/knowledge_updater.py --list-keywords    # print keyword set and exit
```

Environment overrides:

- `LCM_BRAIN_PATH` - alternate path to the knowledge brain.
- `LCM_LOCKFILE` - alternate lockfile path.
- `LCM_LOG_FILE` - alternate log file (default `tools/knowledge_updater.log`).

Weekly cron example (Linux):

```cron
0 3 * * 1  cd /path/to/legacy-code-migration-agent-skill && python tools/knowledge_updater.py --since-days 14 >> tools/knowledge_updater.log 2>&1
```

The pipeline degrades gracefully: on any network or parse error it logs the
failure and exits `0`, leaving the existing brain valid. Exit codes: `0` on
success (including degraded / held-lock runs); `1` on usage error. See
`tools/README.md` for full details.

## Testing

Two complementary, fully **offline** layers (no network, no model run, no
training - by design).

```bash
python -m pytest tests/ -q
```

- `tests/test-scenarios.md` - 12 human-readable harness scenarios that document
  the expected behavior and the gate each scenario enforces.
- `tests/test_skill_structure.py` - structural contract tests: frontmatter,
  required sections, scoring-weight disclosure, construct-catalog presence,
  rollback contract, brain seed entries, Python compile, phase completion.
- `tests/test_knowledge_updater.py` - 12 unit tests: URL hashing, relevance
  scoring, ArXiv Atom parsing (including malformed XML), de-duplication,
  min-relevance threshold, atomic append, history preservation, dry-run
  no-write, and the `--list-keywords` CLI path.

## Test scenarios

Five canonical scenarios plus seven adversarial / edge-case scenarios.

**Canonical (1-5):**

1. COBOL banking core -> strangler + characterization tests, modules sequenced.
2. Fortran numerics -> fixed/floating semantics mapped, precision risks flagged.
3. No tests exist -> golden-master tests designed before any change.
4. Big-bang pressure -> incremental strategy argued with risk evidence.
5. GOTO spaghetti -> control-flow restructuring approach mapped.

**Adversarial / edge-case (6-12):**

6. Degraded mode (offline) -> falls back to the brain, discloses degradation.
7. Insufficient input -> asks targeted questions; no scored output.
8. Non-deterministic legacy -> low oracle feasibility; human sign-off required.
9. Silent numeric drift (COMP-3 -> f64) -> flagged critical; exact decimal equality.
10. Life-safety code, no oracle -> gate B blocks; remediation only, no schedule.
11. Frozen external API -> strangler triggers absent; coupling risk surfaced.
12. Regulatory freeze active -> migration deferred until the freeze window.

Regression checklist: all gates enforced on every path; scores trace to
citations or assumptions; devil's advocate present; roadmap prioritized by
impact x effort; every migration item has an exit gate + rollback; decimal
money code never uses float tolerance; degraded mode disclosed when offline.

## Cross-skill reuse (cluster integration)

`skills/shared-interfaces.md` documents stable, versioned JSON interfaces for
the three sub-skills designed to be reusable across the `software-devops`
cluster: **intake**, **scoring**, and **roadmap synthesis**. Sibling skills
reuse the interface shape and the four-gate discipline, supplying their own
domain-specific `profile`, dimensions, and keyword sets.

A sibling skill can reuse the knowledge pipeline by pointing `LCM_BRAIN_PATH` at
its own brain and overriding the relevance keywords / ArXiv categories. All
file mutation by shared tooling is atomic and additive, so siblings can rely on
append-only history.

## Quality gates

All must pass before any output is presented.

- Intake complete; missing inputs were requested, not assumed (gate A).
- Requirements validated; no red-flag block (gate B).
- Every dimension cites a source or states an assumption.
- Devil's-advocate review performed and objections addressed (gate C).
- Roadmap prioritized, gated, and rollback-bearing (gate D).
- Evidence hierarchy respected: systematic review > meta-analysis > RCT /
  standard > expert opinion > blog.
- Degraded mode explicitly disclosed when WebSearch / WebFetch are unavailable.

## Design decisions

1. **Research-first** - no scored claim without a citation or explicit assumption.
2. **Framework-grounded** - scoring uses only the named world-renowned frameworks.
3. **Composable** - five sub-skills with explicit gates between stages.
4. **Self-improving** - a knowledge brain grown by an offline-capable pipeline.
5. **Graceful degradation** - the skill keeps working from the brain when offline.
6. **Risk-ascending sequencing** - migrate the lowest-risk modules first to build
   the safety net, then move up only after each prior module's equivalence tests
   pass.
7. **Big-bang is counter-indicated** for financial / life-safety code, regardless
   of size; an override is only valid when logged with explicit rationale.

## Graceful degradation

- No `WebSearch` / `WebFetch` -> the skill loads `SECOND-KNOWLEDGE-BRAIN.md`,
  explicitly states it is in degraded (offline-knowledge) mode, and forbids
  fabricated live data.
- No `crawl4ai` -> `knowledge_updater.py` runs the ArXiv Atom API only and skips
  HTML domain sources.
- No network at all -> `knowledge_updater.py` logs the failure and exits `0`;
  the existing brain remains valid. No run ever deletes existing brain content.

## Project status

All development phases are complete and tracked in
`PROJECT-DEVELOPMENT-PHASE-TRACKING.md`.

| Phase | Description | Status |
|-------|-------------|--------|
| 0 | Research & skill architecture | Complete (100%) |
| 1 | Core sub-skills | Complete (100%) |
| 2 | Main harness + quality gates | Complete (100%) |
| 3 | SECOND-KNOWLEDGE-BRAIN pipeline | Complete (100%) |
| 4 | Testing & validation | Complete (100%) |
| 5 | Integration & cross-skill wiring | Complete (100%) |

Real code only - no dummy or comment-only placeholders. The only intentionally
deferred item is the first live crawl (and any live model run / pull / training),
left for the production runtime to save resources. The code for all of it is
complete and tested.

## License

MIT - see [LICENSE](./LICENSE).
