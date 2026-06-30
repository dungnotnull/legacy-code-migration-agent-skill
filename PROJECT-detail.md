# PROJECT-detail.md — Legacy Code Migration (COBOL/Fortran -> Go/Rust)

## Executive Summary
`legacy-code-migration` is a harness skill in the **Software, Code & Infra** cluster (idea #203). Plans and de-risks migration of legacy code to modern languages with behavior-preserving strategies and verification, grounded in migration patterns. It executes a research-first, framework-grounded workflow that ends in a multi-dimensional score and a prioritized, effort/impact-ranked improvement roadmap.

> **Note:** Recommendations are evidence-based decision-support; validate against your specific context before acting.

## Problem Statement
Migrating COBOL/Fortran systems risks silently changing business logic. This skill analyzes legacy code, recommends a migration strategy (rewrite vs transpile vs strangler), maps risky constructs, and designs equivalence verification, grounded in established migration and refactoring patterns.

## Target Users & Use Cases
- Practitioners, learners and small teams who need an expert-grade, evidence-based analysis without hiring a specialist.
- Trigger examples:
  - "Migrate a COBOL batch to Go" → the skill runs its full harness and returns a scored deliverable.
  - "Port Fortran scientific code to Rust" → the skill runs its full harness and returns a scored deliverable.
  - "Legacy code has no tests" → the skill runs its full harness and returns a scored deliverable.
  - "Management wants a full rewrite now" → the skill runs its full harness and returns a scored deliverable.
  - "Code is full of GOTOs" → the skill runs its full harness and returns a scored deliverable.

## Harness Architecture
```
User input
   │
   ▼
[Stage 1 Intake]  sub-codebase-intake
   │
   ▼
[Stage 2 Research]  SECOND-KNOWLEDGE-BRAIN.md + WebSearch/WebFetch
   │
   ▼
[Stage 3 Gate]  requirement validation
   │
   ▼
[Stage 4 Scoring]  sub-strategy-selector  → score vs frameworks
   │
   ▼
[Stage 5 Challenge]  devil's-advocate review
   │
   ▼
[Stage 6 Synthesis]  sub-migration-roadmap  → scored report + roadmap
```

## Full Sub-Skill Catalog
### `sub-codebase-intake`
- **Purpose:** Capture language, size, dependencies, business-criticality and available tests/specs.
- **Inputs:** structured fields from prior stages / user.
- **Outputs:** structured record consumed by the next stage.
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** outputs are complete, evidence-linked, and assumptions are explicit.
### `sub-strategy-selector`
- **Purpose:** Recommend rewrite vs transpile vs strangler and module sequencing by risk.
- **Inputs:** structured fields from prior stages / user.
- **Outputs:** structured record consumed by the next stage.
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** outputs are complete, evidence-linked, and assumptions are explicit.
### `sub-semantic-gap-mapper`
- **Purpose:** Map risky legacy constructs to target-language equivalents and flag correctness hazards.
- **Inputs:** structured fields from prior stages / user.
- **Outputs:** structured record consumed by the next stage.
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** outputs are complete, evidence-linked, and assumptions are explicit.
### `sub-equivalence-verification`
- **Purpose:** Design characterization tests and golden-master comparison to preserve behavior.
- **Inputs:** structured fields from prior stages / user.
- **Outputs:** structured record consumed by the next stage.
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** outputs are complete, evidence-linked, and assumptions are explicit.
### `sub-migration-roadmap`
- **Purpose:** Sequence incremental delivery with rollback and verification gates.
- **Inputs:** structured fields from prior stages / user.
- **Outputs:** structured record consumed by the next stage.
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** outputs are complete, evidence-linked, and assumptions are explicit.

## Evaluation Frameworks
1. **Strangler Fig pattern (Fowler)** — Incremental replacement strategy that reduces big-bang migration risk.
2. **Characterization / golden-master testing** — Capturing legacy behavior as tests to verify equivalence after migration.
3. **Refactoring & design patterns (GoF)** — Structured transformations to modernize architecture safely.
4. **Semantic-gap analysis (numeric/decimal, control flow)** — Mapping legacy constructs (COMP-3 decimals, GOTO, fixed-point) to safe modern equivalents.
5. **Risk-based migration sequencing** — Prioritizing modules by business risk, coupling and change frequency.

## Scoring Dimensions
- Behavior-preservation risk
- Strategy fit
- Test coverage/verifiability
- Incremental delivery
- Dependency/coupling risk
- Maintainability gain

Each dimension is scored 0–100 (or 1–5) with an explicit rationale and at least one cited source or stated assumption. The composite score is a transparent weighted aggregate; weights are disclosed.

## Skill File Format Specification
- Frontmatter: `name` (= `legacy-code-migration`), `description` (one line).
- Required sections: Role & Persona, Workflow (Harness Flow), Sub-skills Available, Tools, Output Format, Quality Gates.

## E2E Execution Flow
1. Parse request; classify the task and detect missing inputs (ask targeted questions).
2. Run intake sub-skill → structured profile.
3. Sync evidence from the knowledge brain; refresh via WebSearch/WebFetch when available; otherwise signal degraded mode.
4. Run the validation gate — **halt and route out** on red flags.
5. Score against frameworks; record evidence per dimension.
6. Devil's-advocate pass: challenge weakest assumptions, seek disconfirming evidence.
7. Synthesize the deliverable: scored report + prioritized roadmap (effort × impact).
8. Run quality gates; only then present output.

## SECOND-KNOWLEDGE-BRAIN Integration
- Sources: ArXiv (cs.SE, cs.PL) + the authoritative domain sources listed in `CLAUDE.md`.
- Crawl config and append format are defined in `tools/knowledge_updater.py` and `SECOND-KNOWLEDGE-BRAIN.md`.

## Supporting Tools Spec — `knowledge_updater.py`
- **Inputs:** crawl query list (below), source URLs, last-run timestamp.
- **Outputs:** appended, de-duplicated, date-stamped entries in `SECOND-KNOWLEDGE-BRAIN.md`.
- **Schedule:** weekly cron.
- **Crawl queries:** `COBOL to modern language migration 2026`, `code translation correctness verification LLM`, `strangler fig modernization case study`, `decimal fixed point semantics migration`

## Quality Gates (must all pass before output)
- Every scored dimension cites a source or states an assumption.
- The applicable safety/compliance gate has passed.
- The devil's-advocate review has been performed and its objections addressed.
- The roadmap items are prioritized by effort × impact and are actionable.
- Evidence hierarchy respected (systematic review > meta-analysis > RCT/standard > expert opinion > blog).

## Test Scenarios
1. **COBOL banking core** — *User:* "Migrate a COBOL batch to Go" → *Skill:* Recommends strangler + characterization tests, sequences modules. (**Gate:** Equivalence verification mandatory.)
2. **Fortran numerics** — *User:* "Port Fortran scientific code to Rust" → *Skill:* Maps fixed/floating semantics, flags precision risks. (**Gate:** Numeric-equivalence tests required.)
3. **No tests exist** — *User:* "Legacy code has no tests" → *Skill:* Designs golden-master tests before any change. (**Gate:** No migration before characterization tests.)
4. **Big-bang pressure** — *User:* "Management wants a full rewrite now" → *Skill:* Argues incremental strategy with risk evidence. (**Gate:** Risk trade-off documented.)
5. **GOTO spaghetti** — *User:* "Code is full of GOTOs" → *Skill:* Maps control-flow restructuring approach. (**Gate:** Control-flow hazards flagged.)

## Key Design Decisions
1. Research-first: no scored claim without a citation or explicit assumption.
2. Framework-grounded: scoring uses only the named world-renowned frameworks above.
3. Composable sub-skills (≥3) with explicit gates between stages.
4. Self-improving knowledge brain via the crawl pipeline.
5. Graceful degradation when WebSearch/WebFetch are unavailable.
