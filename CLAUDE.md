# CLAUDE.md - Legacy Code Migration (COBOL/Fortran -> Go/Rust)

**Skill name:** `legacy-code-migration`
**Source idea:** #203 (ideas.md)
**Cluster:** Software, Code & Infra (`software-devops`)
**Tagline:** Plans and de-risks migration of legacy code to modern languages with behavior-preserving strategies and verification, grounded in migration patterns.
**Current phase:** Phase 5 - Integration & Cross-Skill Wiring (complete). All phases 0-5 done.

## Problem This Skill Solves
Migrating COBOL/Fortran systems risks silently changing business logic. This skill analyzes legacy code, recommends a migration strategy (rewrite vs transpile vs strangler), maps risky constructs, and designs equivalence verification, grounded in established migration and refactoring patterns.

## Harness Flow Summary
1. **Intake** -> `sub-codebase-intake` gathers a structured, evidence-linked profile.
2. **Research / evidence sync** -> consult `SECOND-KNOWLEDGE-BRAIN.md`; refresh via WebSearch/WebFetch when available; otherwise disclose degraded mode.
3. **Gate** -> requirement validation runs before analysis.
4. **Analysis / scoring** -> `sub-strategy-selector` scores against named frameworks; `sub-semantic-gap-mapper` + `sub-equivalence-verification` supply evidence.
5. **Challenge** -> devil's-advocate review stress-tests assumptions and evidence.
6. **Synthesize** -> `sub-migration-roadmap` produces the scored deliverable + prioritized, gated, rollback-bearing roadmap.

**Quality gate:** the devil's-advocate review MUST pass before output; every scored claim must trace to a cited source or stated assumption. No output path bypasses the gates (A intake, B requirements, C devil's advocate, D roadmap).

## Sub-skills
- `skills/sub-codebase-intake.md` - structured profile + clarifying questions; owns the source of truth.
- `skills/sub-strategy-selector.md` - scoring engine; rewrite/transpile/strangler + per-module sequencing (risk-ascending).
- `skills/sub-semantic-gap-mapper.md` - COBOL/Fortran construct catalog -> target idioms + hazard severity.
- `skills/sub-equivalence-verification.md` - oracle design (golden master / differential / property) + numeric tolerances + CI gate.
- `skills/sub-migration-roadmap.md` - phased, gated, rollback-bearing roadmap (the output contract).
- `skills/shared-interfaces.md` - documented cross-skill reuse interfaces (Phase 5).

## Evaluation Frameworks (world-renowned, citable)
- **Strangler Fig pattern (Fowler)** - incremental replacement, per-step rollback.
- **Characterization / golden-master testing** - M. Feathers; capture legacy behavior as tests.
- **Refactoring & design patterns (GoF)** - refactor hazards before translation.
- **Semantic-gap analysis (numeric/decimal, control flow)** - COMP-3/EBCDIC/GOTO/COMMON mapping.
- **Risk-based migration sequencing** - IEEE Software / ICSME; migrate risk-ascending.

## Scoring Dimensions & Weights (disclosed)
| Dimension | Weight |
|-----------|--------|
| Behavior-preservation risk | 0.25 |
| Strategy fit | 0.20 |
| Test coverage / verifiability | 0.20 |
| Incremental delivery | 0.15 |
| Dependency / coupling risk | 0.10 |
| Maintainability gain | 0.10 |

## Tools Required
- `WebSearch`, `WebFetch` - live evidence (graceful degradation to the knowledge brain).
- `Read`, `Write` - load the knowledge brain; emit the deliverable.
- `Bash` - run `tools/knowledge_updater.py` (ArXiv Atom API + optional crawl4ai).

## Knowledge Sources
- **ArXiv categories:** cs.SE, cs.PL (via `export.arxiv.org/api/query`).
- [Martin Fowler / refactoring.com](https://martinfowler.com/) - Strangler fig and migration patterns.
- [IEEE Software / ICSME](https://www.computer.org/csdl/magazine/so) - maintenance and migration research.
- [Rust / Go official docs](https://doc.rust-lang.org/) - target-language idioms and safety guarantees.
- [GnuCOBOL / Fortran standards](https://gnucobol.sourceforge.io/) - legacy-language semantics references.
- [arXiv cs.SE (code translation)](https://arxiv.org/list/cs.SE/recent) - LLM code-translation research.

## Supporting Tools
- `tools/knowledge_updater.py` - ArXiv Atom API + optional crawl4ai pipeline that grows `SECOND-KNOWLEDGE-BRAIN.md` (recommended weekly cron; see `tools/README.md`).

## Testing
- `tests/test-scenarios.md` - 12 scenarios (5 canonical + 7 adversarial/edge-case).
- `tests/test_skill_structure.py` - structural contract tests for all skill files.
- `tests/test_knowledge_updater.py` - offline unit tests for the pipeline (no network/model).
- Run: `pytest tests/ -q`.

## Active Development Tasks
- [x] Scaffold all required deliverables
- [x] Define frameworks, sub-skills and scoring dimensions
- [x] Author knowledge brain v1 and crawl pipeline (ArXiv Atom API, dedup, atomic append)
- [x] Seed brain with 5 foundational dated/hashed references
- [x] Expand test scenarios to 12 (adversarial + edge-case beyond initial 5)
- [x] Add executable pytest suites (structural + pipeline unit tests)
- [x] Document shared sub-skill interfaces for cluster reuse (Phase 5)
- [x] Opensource readiness (README, LICENSE, .gitignore)
- [ ] First scheduled live crawl (deferred to production runtime to save resources)

## Related Root Docs
- `PROJECT-detail.md` - full technical spec
- `PROJECT-DEVELOPMENT-PHASE-TRACKING.md` - phase roadmap (all phases complete)
- `SECOND-KNOWLEDGE-BRAIN.md` - living domain knowledge base
- `README.md` - opensource entry point
