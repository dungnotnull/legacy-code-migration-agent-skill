---
name: legacy-code-migration__sub-strategy-selector
description: Sub-skill of legacy-code-migration - Recommend rewrite vs transpile vs strangler and module sequencing by risk, scored against named frameworks.
---

## Purpose
Select a migration strategy (and per-module sub-strategies) and score it against the named world-renowned frameworks. This sub-skill is the **scoring engine** of the harness: it converts the intake profile + semantic-gap + equivalence-verification outputs into the six scoring dimensions with explicit rationale and citations.

## Inputs
- `profile` from `sub-codebase-intake`.
- `hazard_prescreen` from `sub-codebase-intake`.
- `semantic_gap_map` from `sub-semantic-gap-mapper` (may be empty on first pass; the harness runs a pre-scan).
- `equivalence_plan` from `sub-equivalence-verification` (feasibility signal only).
- Relevant entries from `SECOND-KNOWLEDGE-BRAIN.md`.

## Strategy decision rubric
Three candidate strategies, each with explicit triggers. The selector picks the **lowest-risk feasible** option per module and a default for the codebase as a whole.

| Strategy | Trigger (AND of) | Typical risk profile | Key framework |
|----------|------------------|----------------------|---------------|
| **Strangler Fig (incremental)** | A seam exists (file/queue/API boundary) OR can be introduced; tests or golden-master are feasible; `business_criticality` in {financial, life_safety, operational} | Low blast radius, reversible, long duration | Strangler Fig pattern (Fowler) |
| **Transpile (source-to-source)** | Dialect is well-supported by a mature transpiler; semantic-gap map is mostly mechanical (no arbitrary GOTO into PERFORM, no dynamic ALTER); equivalence tests exist or can be generated | Medium: transpiler fidelity risk; fast if tooling mature | Semantic-gap analysis + Characterization testing |
| **Full rewrite (big-bang)** | Codebase is small (`total_loc` < ~5k) AND `business_criticality` == low AND no active regulatory freeze AND team has target expertise AND a behavior oracle exists | High blast radius, only acceptable when risk is genuinely low | Risk-based sequencing (counter-indicator) |

> When `business_criticality` is `financial` or `life_safety`, big-bang is **counter-indicated** regardless of size; the selector MUST record the disconfirming argument explicitly. This is the gate the "big-bang pressure" scenario (Scenario 4) is designed to catch.

### Module sequencing priority (risk-based)
Rank modules by `priority_score = w_r * risk + w_c * coupling + w_f * change_frequency`, normalized to [0,1]:
- `risk` from `business_criticality` mapped {life_safety=1.0, financial=0.9, operational=0.5, low=0.2}.
- `coupling` from `dependencies` count, normalized by max in inventory.
- `change_frequency` mapped {active=1.0, occasional=0.5, frozen=0.1}.
- Default weights `w_r=0.5, w_c=0.3, w_f=0.2` (disclosed; overridable in `migration_constraints`).
- **Sequencing rule:** migrate lowest-priority (lowest-risk, lowest-coupling, frozen) modules first to build the safety net, then move up the priority ladder only after equivalence tests pass for each prior module. This is the inverse of "fix the worst first" and is the documented rationale.

## Scoring dimensions (0-100 each, with rationale + citation/assumption)
| Dimension | What it measures | Scoring guide |
|-----------|------------------|---------------|
| Behavior-preservation risk | Likelihood the strategy silently changes business logic | 100 = fully characterized & tested; 0 = no oracle, high-stakes. Reduce by 25 if numeric semantics unmapped; by 20 if control-flow hazards unmapped. |
| Strategy fit | How well the chosen strategy matches the triggers above | 100 = all triggers met; 0 = triggers violated. |
| Test coverage / verifiability | Can equivalence be proven? | 100 = characterization tests + golden master; 0 = no tests, no oracle. |
| Incremental delivery | Reversibility & rollback safety | 100 = strangler with per-step rollback; 0 = big-bang. |
| Dependency / coupling risk | External-system blast radius | 100 = isolated; 0 = tightly coupled to frozen external APIs. |
| Maintainability gain | Long-term readability/extensibility uplift | 100 = idiomatic target; 0 = 1:1 mechanical port retaining all smells. |

### Composite score (transparent, weights disclosed)
```
composite = 0.25*behavior_preservation + 0.20*strategy_fit + 0.20*test_verifiability
          + 0.15*incremental_delivery + 0.10*dependency_coupling + 0.10*maintainability_gain
```
Weights are chosen to bias toward behavior preservation and verifiability (the two failure modes that cause silent business-logic drift). They are disclosed in every report and overridable via `migration_constraints` with a logged rationale.

## Procedure
1. **Validate** that the intake profile passed its quality gate; if not, halt and route back to intake.
2. **Pre-scan** semantic-gap hazards for each module (call `sub-semantic-gap-mapper` mentally / via the harness).
3. **Select** the codebase-level strategy using the rubric; record which triggers were met and which were absent.
4. **Select** per-module sub-strategies; a strangler codebase may still transpile or rewrite individual leaf modules.
5. **Score** all six dimensions with a one-line rationale and a `cite_or_assume` entry per dimension.
6. **Sequence** modules with the priority formula; emit the ordered list.
7. **Flag** any dimension where the strategy violates a trigger (this feeds the devil's-advocate stage).

## Output (structured record)
```json
{
  "sub_skill": "sub-strategy-selector",
  "version": "1.0",
  "codebase_strategy": "strangler|transpile|rewrite",
  "strategy_triggers_met": [],
  "strategy_triggers_absent": [],
  "counter_indicators_addressed": [],
  "module_strategies": [{"module":"", "strategy":"", "rationale":"", "priority_score":0.0, "sequence_rank":0}],
  "scores": {
    "behavior_preservation_risk": {"score":0, "rationale":"", "cite_or_assume":""},
    "strategy_fit": {"score":0, "rationale":"", "cite_or_assume":""},
    "test_coverage_verifiability": {"score":0, "rationale":"", "cite_or_assume":""},
    "incremental_delivery": {"score":0, "rationale":"", "cite_or_assume":""},
    "dependency_coupling_risk": {"score":0, "rationale":"", "cite_or_assume":""},
    "maintainability_gain": {"score":0, "rationale":"", "cite_or_assume":""}
  },
  "composite_score": 0,
  "composite_weights": {},
  "sequencing": [{"rank":0, "module":"", "priority_score":0.0, "strategy":"", "gate_before_proceeding":""}]
}
```

## Quality Gate
- [ ] Every dimension has a numeric score AND a `cite_or_assume` entry (citation URL or `ASSUMPTION: <text>`).
- [ ] Big-bang is never selected for `financial`/`life_safety` without an explicit counter-indicator note.
- [ ] `composite_weights` are disclosed and match the formula (or override is logged with rationale).
- [ ] Sequencing is risk-ascending (low-risk first) with the documented formula, not subjective ranking.
- [ ] At least one trigger-absence is surfaced for the devil's-advocate stage when present.

## References
- Strangler Fig pattern - Martin Fowler, https://martinfowler.com/bliki/StranglerFigApplication.html
- Risk-based migration sequencing - IEEE Software / ICSME maintenance literature.
- Semantic-gap analysis - see `sub-semantic-gap-mapper`.
