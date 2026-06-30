---
name: legacy-code-migration__sub-codebase-intake
description: Sub-skill of legacy-code-migration - Capture language, size, dependencies, business-criticality and available tests/specs into a structured profile for downstream scoring.
---

## Purpose
Capture and normalize a complete, evidence-linked profile of the legacy codebase so that every downstream stage (strategy selection, semantic-gap mapping, equivalence verification, roadmap) operates on the same structured record rather than ad-hoc prose. This sub-skill owns the **single source of truth** for the analysis: if a field is unknown it must be explicitly marked `UNKNOWN`, never silently defaulted.

## Inputs
The intake stage accepts free-form user input plus, when available, artifacts read with `Read` (manifests, build files, directory listings, test reports). It also consults `SECOND-KNOWLEDGE-BRAIN.md` for language-specific hazard checklists.

### Required input fields (gathered or requested, never assumed)
| Field | Type | Why needed | If missing |
|-------|------|-----------|------------|
| `source_language` | enum{COBOL, Fortran, PL/I, other} | Selects hazard catalog & numeric model | ASK (cannot score without it) |
| `source_dialect` | string (e.g. COBOL-85, Enterprise COBOL 6.3, Fortran 77/90/2008) | Determines semantic-gap surface | ASK; fall back to `-85`/`F77` only after explicit assumption |
| `target_language` | enum{Go, Rust, other} | Selects target idioms & safety model | ASK |
| `module_inventory` | list of `{name, loc, role, business_criticality}` | Drives sequencing & risk weighting | ASK or derive from a directory listing |
| `total_loc` | int | Size/risk proxy | ASK; if refused, mark `UNKNOWN` and cap confidence |
| `dependencies` | list (external systems, data sources, file formats) | Coupling-risk dimension | ASK; mark `UNKNOWN` if not supplied |
| `business_criticality` | enum{life_safety, financial, operational, low} | Weights behavior-preservation risk | ASK (hard gate; cannot assume) |
| `available_tests` | list + coverage estimate | Test-coverage dimension | ASK; `none` is a valid, high-signal answer |
| `specs_or_documentation` | list + confidence | Verifiability dimension | ASK; `none` is valid |
| `change_frequency` | enum{active, occasional, frozen} | Sequencing priority | ASK; default `frozen` only as stated assumption |
| `regulatory_constraints` | list (e.g. SOX, Basel, FDA 21 CFR Part 11) | Compliance gate | ASK |
| `migration_constraints` | list (deadline, budget, freeze windows, team skill) | Strategy feasibility | ASK |
| `team_skill_target` | enum{none, junior, senior, expert} | Strategy feasibility | ASK |

> The intake sub-skill MUST ask targeted clarifying questions for any required field that is missing. It MUST NOT infer `business_criticality`, `regulatory_constraints`, or `available_tests` from the source language alone.

## Procedure
1. **Parse** the user request into the fields above. Map synonyms (e.g. "batch" -> `role: batch`, "online CICS" -> `role: online`).
2. **Normalize**: lowercase enums, coerce numeric strings to ints, strip whitespace, collapse duplicate modules by name.
3. **Gap detection**: build the `missing[]` list. For each missing *required* field, produce exactly one targeted question (never a wall of questions). For *optional* fields, record `UNKNOWN` and proceed.
4. **Evidence tagging**: for every populated field, record `evidence` = one of `{user_stated, derived_from_artifact, assumption}` plus a short note. No field may carry an unstated provenance.
5. **Hazard pre-screen**: using `source_language` + `source_dialect`, attach the relevant hazard checklist from the knowledge brain (e.g. COBOL -> COMP-3 decimals, PERFORM THRU, REDEFINES, file status codes; Fortran -> COMMON blocks, EQUIVALENCE, implicit typing, fixed-form columns).
6. **Confidence assignment**: compute `intake_confidence` in [0,1] = `populated_required / total_required`, reduced by 0.15 if `business_criticality` is `UNKNOWN` and by 0.1 if `available_tests` is `UNKNOWN`.
7. **Emit** the structured record below. Do not begin scoring until the record is returned to the harness (the gate stage validates it).

## Output (structured record)
```json
{
  "sub_skill": "sub-codebase-intake",
  "version": "1.0",
  "intake_confidence": 0.0,
  "missing_required_fields": [],
  "clarifying_questions": [],
  "profile": {
    "source_language": "",
    "source_dialect": "",
    "target_language": "",
    "total_loc": 0,
    "modules": [{"name":"", "loc":0, "role":"", "business_criticality":""}],
    "dependencies": [],
    "business_criticality": "",
    "available_tests": {"count":0, "coverage_estimate":0.0, "types":[]},
    "specs_or_documentation": {"items":[], "confidence":"low|medium|high"},
    "change_frequency": "",
    "regulatory_constraints": [],
    "migration_constraints": [],
    "team_skill_target": ""
  },
  "hazard_prescreen": [{"construct":"", "risk":"", "notes":""}],
  "provenance": {"field_name": {"source":"user_stated|derived_from_artifact|assumption", "note":""}}
}
```

## Quality Gate (must pass before downstream use)
- [ ] Every *required* field is populated or appears in `clarifying_questions`.
- [ ] No required field is silently defaulted; every populated field has a `provenance` entry.
- [ ] `business_criticality` and `available_tests` are never inferred from language alone.
- [ ] `hazard_prescreen` references at least one construct from the knowledge brain for the detected dialect.
- [ ] `intake_confidence` is computed by the documented formula, not estimated.
- [ ] Output is the JSON record above, not prose-only.

## References
- Knowledge brain: `SECOND-KNOWLEDGE-BRAIN.md` -> "Semantic-gap analysis" and "Authoritative Data Sources".
- GnuCOBOL / Fortran standards for dialect-specific semantics.
