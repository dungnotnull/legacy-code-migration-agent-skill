---
name: legacy-code-migration__shared-interfaces
description: Documented shared sub-skill interfaces so sibling skills in the software-devops cluster can reuse intake, scoring and roadmap patterns.
---

## Purpose
Phase 5 integration. Define stable, language-agnostic interfaces for the three
sub-skills designed to be reusable across the `software-devops` cluster:
**intake**, **scoring**, and **roadmap synthesis**. Sibling skills (e.g. CI/CD
hardening, incident-response, refactoring assessment) can adopt these interfaces
without depending on COBOL/Fortran specifics.

## Reuse contract (what siblings MAY import)
Sibling skills reuse the *interface shape and the gate discipline*, not the
legacy-specific construct catalogs. They supply their own `hazard_prescreen`
keyword set and their own scoring dimensions while keeping the JSON record
envelope and the four-gate pipeline.

## Shared interface: intake
```
Input:  free-form user request + optional artifacts (Read)
Output: {
  "sub_skill": "<cluster-skill>__sub-intake",
  "intake_confidence": float,          # populated_required / total_required
  "missing_required_fields": [...],
  "clarifying_questions": [...],       # one targeted question per missing required field
  "profile": { ... },                  # skill-specific structured record
  "provenance": { field: {source, note} }
}
Gate A: every required field populated or in clarifying_questions; no silent defaults.
```
Reused by any skill that must gather a structured profile before scoring. The
legacy skill's `profile` schema (COBOL/Fortran modules, business_criticality...)
is an example specialization; siblings define their own `profile` fields but
keep `intake_confidence` + `provenance` + `clarifying_questions`.

## Shared interface: scoring
```
Input:  profile (+ optional gap/verification evidence)
Output: {
  "sub_skill": "<cluster-skill>__sub-scorer",
  "strategy": "...",                  # skill-specific decision
  "scores": { "<dimension>": {"score":0-100,"rationale":"","cite_or_assume":""} },
  "composite_score": 0,
  "composite_weights": {...},          # disclosed; override logged
  "sequencing": [{"rank":0,"item":"","priority_score":0.0,"gate_before_proceeding":""}]
}
Rule: every dimension MUST carry a cite_or_assume entry (citation URL or ASSUMPTION text).
```
Reusable rule: "no scored claim without a citation or explicit assumption" and
"composite weights disclosed". Siblings choose their own dimensions but inherit
the evidence-linking rule and weight-disclosure rule.

## Shared interface: roadmap synthesis
```
Input:  scores + sequencing + gate_status
Output: {
  "gate_status": "pass|conditional|block",
  "headline": {"composite_score":0,"confidence":"low|medium|high"},
  "findings": {"strengths":[],"gaps":[],"risks":[]},
  "roadmap": [{"rank":1,"action":"","entry_gate":"","exit_gate":"","rollback":"",
               "impact":0.0,"effort":0.0,"priority":0.0,"depends_on":[],
               "rationale":"","cite_or_assume":""}],
  "sources": [{"citation":"","tier":"","used_for":""}],
  "assumptions": [],
  "disclaimer": "..."
}
Gates C+D: devil's-advocate addressed; no roadmap item lacks exit_gate+rollback; block => remediation only.
```
Reusable: the rollback-bearing, gated-roadmap contract and the block-remediation
behavior are cluster-wide.

## Gate discipline (cluster-wide invariant)
| Gate | Owner | Invariant |
|------|-------|-----------|
| A intake | intake sub-skill | no silent defaults; targeted questions for missing required fields |
| B requirements | main harness | red-flag blocks halt before scoring |
| C devil's advocate | main harness | challenges raised AND addressed before output |
| D roadmap | roadmap sub-skill | every action gated + rollback; block => remediation only |

## Evidence hierarchy (cluster-wide)
systematic review > meta-analysis > RCT / standard > expert opinion > blog.
Trend-sensitive figures must be refreshed at analysis time or the skill must
disclose degraded (offline-knowledge) mode.

## How a sibling skill wires in (recipe)
1. Copy the four-gate pipeline from `skills/main.md`.
2. Author a skill-specific `sub-<domain>-intake.md` following the intake interface.
3. Author a scorer using the scoring interface with domain-specific dimensions.
4. Author a roadmap sub-skill using the synthesis interface.
5. Reuse `SECOND-KNOWLEDGE-BRAIN.md` schema + `tools/knowledge_updater.py` by
   pointing `LCM_BRAIN_PATH` at the sibling brain and overriding
   `ARXIV_CATEGORIES` / `RELEVANCE_KEYWORDS` via configuration.
6. Add scenarios to `tests/test-scenarios.md` and run `pytest tests/ -q`.

## Compatibility commitments
- The JSON envelopes above are versioned (`"version": "1.0"`); breaking changes
  bump the version and are documented in this file.
- `tools/knowledge_updater.py` keeps a stable CLI (`--dry-run`, `--brain`,
  `--no-crawl4ai`, `--list-keywords`) and environment overrides
  (`LCM_BRAIN_PATH`, `LCM_LOCKFILE`, `LCM_LOG_FILE`).
- All file mutation by shared tooling is atomic and additive (never deletes
  existing brain content), so siblings can rely on append-only history.
