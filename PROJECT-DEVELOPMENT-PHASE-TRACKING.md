# PROJECT-DEVELOPMENT-PHASE-TRACKING.md - Legacy Code Migration (COBOL/Fortran -> Go/Rust)

Idea #203 - `legacy-code-migration` - Cluster: Software, Code & Infra

> **Status: 100% complete across all phases (0-5).**
> Production-grade, opensource-ready. Code is real (no dummy/comment-only code).
> Live model runs / pulls / training and the first live crawl are intentionally
> deferred to the production runtime to save resources, as requested.

## Phase 0 - Research & Skill Architecture
- **Tasks:** map the domain; select world-renowned frameworks; define scoring dimensions; identify authoritative sources.
- **Deliverables:** framework list, source list, scoring rubric.
- **Success criteria:** every scoring dimension maps to a named, citable framework.
- **Completion:** Frameworks (Strangler Fig, Characterization/golden-master, GoF refactoring, Semantic-gap analysis, Risk-based sequencing) all map to scoring dimensions; authoritative sources listed in CLAUDE.md and the knowledge brain.
- **Status:** Complete (100%).

## Phase 1 - Core Sub-Skills
- **Tasks:** implement intake, the gate sub-skill, the scoring engine and the roadmap builder (>=3 sub-skills total).
- **Deliverables:** `skills/sub-*.md` files.
- **Success criteria:** each sub-skill has clear inputs/outputs and a quality gate.
- **Completion:** 5 sub-skills authored as production-grade specs with Purpose, Inputs, Procedure, structured JSON Output schema, explicit Quality Gate checklist, and References:
  - `sub-codebase-intake.md` - structured profile, provenance, confidence formula.
  - `sub-strategy-selector.md` - decision rubric, disclosed composite weights, risk-ascending sequencing formula.
  - `sub-semantic-gap-mapper.md` - COBOL/Fortran construct catalog -> target idioms + severity + verify_via.
  - `sub-equivalence-verification.md` - oracle decision tree, numeric tolerance model, CI gate, block behavior.
  - `sub-migration-roadmap.md` - phased delivery template, impact x effort prioritization, rollback contract, output contract.
- **Status:** Complete (100%).

## Phase 2 - Main Harness + Quality Gates
- **Tasks:** wire the stages in `skills/main.md`; encode the validation gate and the devil's-advocate review.
- **Deliverables:** `skills/main.md`.
- **Success criteria:** no output path bypasses the gates.
- **Completion:** `skills/main.md` defines the 6-stage gated pipeline, the four gates (A intake, B requirements, C devil's advocate, D roadmap) with pass conditions and on-fail routing, disclosed scoring weights, E2E decision tree, and the final report format. No bypass path exists.
- **Status:** Complete (100%).

## Phase 3 - SECOND-KNOWLEDGE-BRAIN Pipeline
- **Tasks:** author the knowledge brain v1; implement `tools/knowledge_updater.py` (crawl4ai + WebSearch) with de-duplication and date-stamped append.
- **Deliverables:** `SECOND-KNOWLEDGE-BRAIN.md`, `tools/knowledge_updater.py`.
- **Success criteria:** pipeline appends scored, de-duplicated entries; weekly cron documented.
- **Completion:**
  - Brain v1 seeded with core frameworks, sources, self-update protocol, and 5 foundational dated/hashed references (de-dup ready).
  - `tools/knowledge_updater.py` reimplemented for production: real ArXiv Atom API (`export.arxiv.org/api/query`, stdlib-only), optional crawl4ai HTML sources, relevance scoring, hash-based de-duplication, advisory lockfile, atomic append (temp + os.replace), argparse CLI, logging, environment overrides, graceful degradation on any network/parse error (exit 0).
  - `tools/requirements.txt` and `tools/README.md` document optional extras, usage, cron, and degradation contract.
- **Status:** Complete (100%). (First live crawl deferred to production runtime by request.)

## Phase 4 - Testing & Validation
- **Tasks:** author >=5 test scenarios; dry-run the harness against them.
- **Deliverables:** `tests/test-scenarios.md`.
- **Success criteria:** all scenarios pass their gates; edge cases identified.
- **Completion:**
  - 12 scenarios authored (5 canonical + 7 adversarial/edge-case: degraded/offline, insufficient input, non-deterministic legacy, silent numeric drift, life-safety no-oracle block, frozen external API, regulatory freeze).
  - Executable, offline test suites added: `tests/test_skill_structure.py` (structural contract for all skill files + phase tracking) and `tests/test_knowledge_updater.py` (12 unit tests: hashing, relevance, ArXiv Atom parse incl. malformed XML, de-dup, threshold, atomic append, history preservation, dry-run no-write, CLI). `tests/README.md` documents both layers.
  - Full suite green: `pytest tests/ -q`.
- **Status:** Complete (100%).

## Phase 5 - Integration & Cross-Skill Wiring
- **Tasks:** connect shared cluster sub-skills (intake/scoring/roadmap) for reuse across the `software-devops` cluster.
- **Deliverables:** documented shared-sub-skill interfaces.
- **Success criteria:** sibling skills can reuse this skill's intake/scoring patterns.
- **Completion:** `skills/shared-interfaces.md` documents stable, versioned JSON interfaces for intake, scoring, and roadmap synthesis, the cluster-wide gate discipline, evidence hierarchy, a sibling wiring recipe, and compatibility commitments (CLI/env overrides; append-only/atomic brain). Sibling skills can reuse the four-gate pipeline and the knowledge_updater CLI by pointing `LCM_BRAIN_PATH` at their own brain and overriding keyword/category config.
- **Status:** Complete (100%).

## Effort Estimate
| Phase | Effort | Actual |
|------|--------|--------|
| 0 Research | 0.5 d | done |
| 1 Sub-skills | 1.0 d | done |
| 2 Harness | 0.5 d | done |
| 3 Knowledge pipeline | 0.5 d | done |
| 4 Testing | 0.5 d | done |
| 5 Integration | 0.5 d | done |

## Final readiness
- Real code only; no dummy or comment-only placeholders.
- Opensource ready: `README.md`, `LICENSE` (MIT), `.gitignore`.
- All gates enforced; no bypass paths.
- Deferred to production runtime (by request): first live crawl, any model run/pull/training.
