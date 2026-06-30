---
name: legacy-code-migration__sub-migration-roadmap
description: Sub-skill of legacy-code-migration - Sequence incremental delivery with rollback and verification gates into a prioritized, effort x impact roadmap.
---

## Purpose
Synthesize the upstream scored records into the final deliverable: a prioritized, actionable roadmap where each step has an entry gate, an exit (equivalence) gate, and a rollback path. This sub-skill owns the **output contract** of the skill - the report the user receives. It refuses to emit a roadmap for any module whose equivalence gate is `block`.

## Inputs
- `profile` from `sub-codebase-intake`.
- `scores` and `sequencing` from `sub-strategy-selector`.
- `gaps`/`module_gap_load` from `sub-semantic-gap-mapper`.
- `module_plans` and `gate_status` from `sub-equivalence-verification`.

## Prioritization: impact x effort
Each roadmap item gets `impact` (0-1) and `effort` (0-1), then `priority = impact / max(0.05, effort)` (impact-first when tied).

- **impact** is derived from `priority_score` of the module's risk to the business (from strategy-selector sequencing) corrected upward by 0.2 when it unblocks a high-coupling dependency.
- **effort** is derived from `module_gap_load` (higher gap load -> higher effort) plus a fixed cost per critical semantic gap (0.05) and per external dependency (0.03).
- Effort and impact are disclosed numeric estimates; the report states them as estimates, not guarantees.

## Roadmap item schema
```json
{
  "rank": 1,
  "phase": "preparation|characterization|scaffold|migration|cutover|monitor",
  "module": "",
  "action": "",
  "entry_gate": "",
  "exit_gate": "",
  "rollback": "",
  "impact": 0.0,
  "effort": 0.0,
  "priority": 0.0,
  "depends_on": [],
  "rationale": "",
  "cite_or_assume": ""
}
```

## Phased delivery template (Strangler default)
1. **Preparation** - tooling, CI equivalence gate, golden-master capture (immutable, hashed). Exit gate: golden master committed & CI green.
2. **Characterization** - characterization tests for every branch mapped in the gap analysis. Exit gate: coverage of all `critical`/`high` gaps.
3. **Scaffold** - introduce the seam (facade/queue/anti-corruption layer) with the legacy still serving traffic. Exit gate: shadow traffic parity, no production callers removed.
4. **Migration** - migrate modules in **risk-ascending** order (lowest priority_score first). Each module: entry gate = upstream equivalence passing; exit gate = differential/golden-master parity at the module's tolerance.
5. **Cutover** - per-module feature-flagged switch; rollback = revert flag. Exit gate: production parity metrics over the observation window.
6. **Monitor** - golden-master re-runs + parity alerts; sunset legacy only after N successful observation windows (N defaults to 4; configurable via `migration_constraints`).

> For `transpile`/`rewrite` strategies the phases collapse (no scaffold) but the characterization and exit gates remain mandatory.

## Rollback contract
Every `migration`/`cutover` item MUST specify a concrete rollback:
- Strangler: revert the route/feature flag; legacy path remains until sunset.
- Transpile: keep generated source under VCS; revert to previous transpiler commit.
- Rewrite: feature-flag the new implementation; keep legacy available until observation window passes.
A roadmap item without a `rollback` field fails the quality gate.

## Procedure
1. **Validate gate_status**: if `block`, emit only the blocking reasons + remediation actions, not a migration schedule. If `conditional`, include the conditions as preparation-phase items.
2. **Build** items per module following the phased template; respect `sequencing` order.
3. **Compute** impact/effort/priority per the formulas; sort by `priority` descending (impact-first on ties).
4. **Attach** entry/exit gates and rollback to every migration/cutover item.
5. **Compose** the final report (summary, dimension scores, findings, roadmap, sources/assumptions, disclaimer).

## Output (the final deliverable contract)
```json
{
  "sub_skill": "sub-migration-roadmap",
  "version": "1.0",
  "gate_status": "pass|conditional|block",
  "headline": {"composite_score":0, "confidence":"low|medium|high", "strategy":""},
  "dimension_scores": "<echo of sub-strategy-selector scores>",
  "findings": {"strengths":[], "gaps":[], "risks":[]},
  "roadmap": ["<roadmap item schema>"],
  "sources": [{"citation":"", "tier":"systematic_review|meta_analysis|rct|standard|expert_opinion|blog", "used_for":""}],
  "assumptions": [],
  "devils_advocate": {"challenges":[], "adjustments":[]},
  "disclaimer": "Recommendations are evidence-based decision-support; validate against your specific context before acting."
}
```

## Quality Gate (must all pass before presenting output)
- [ ] No migration/cutover item lacks an `exit_gate` or `rollback`.
- [ ] Roadmap is sorted by `priority` (impact / effort) descending.
- [ ] `gate_status == block` produces no migration schedule, only remediation.
- [ ] Every scored dimension is echoed with its rationale and citation/assumption.
- [ ] Devil's-advocate section is populated (challenges + adjustments) - populated by the harness challenge stage, never blank.
- [ ] Sources list respects the evidence hierarchy (systematic review > meta-analysis > RCT/standard > expert opinion > blog).
- [ ] Disclaimer present verbatim.

## References
- Strangler Fig pattern (Fowler) - phasing.
- Risk-based migration sequencing - ordering.
- Characterization / golden-master testing - exit gates.
