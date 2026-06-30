---
name: legacy-code-migration__sub-equivalence-verification
description: Sub-skill of legacy-code-migration - Design characterization tests and golden-master comparison to preserve behavior across the migration, with oracles and tolerances.
---

## Purpose
Design the **behavior oracle** that makes the migration verifiable. Without an oracle the `behavior_preservation_risk` score is forced low and the gate (Scenario 3) blocks migration. This sub-skill specifies characterization tests, golden-master capture, differential testing, and numeric tolerances keyed to the semantic-gap map.

> **Hard gate:** no production migration step may proceed until the equivalence plan for that module is implemented and passing. This is non-negotiable for `financial`/`life_safety` code.

## Inputs
- `profile` (esp. `available_tests`, `business_criticality`, `regulatory_constraints`).
- `gaps` and `module_gap_load` from `sub-semantic-gap-mapper`.
- `sequencing` from `sub-strategy-selector` (to know module order).

## Oracle selection (decision tree)
1. **Existing test suite present?** -> extend it as the primary oracle; add characterization tests for any untested branch.
2. **No tests but stable inputs/outputs?** -> **golden master**: capture legacy outputs over a curated input corpus, diff against target outputs.
3. **Non-deterministic (time/random/IO)?** -> freeze seeds/clocks; if impossible, mark `oracle_feasibility = low` and require human sign-off.
4. **Purely numeric?** -> **property-based / differential testing** with ULP/decimal tolerances (see below).
5. **No oracle feasible at all?** -> migration is **blocked** for that module until an oracle is constructed (record as gate failure).

## Numeric tolerance model
Divergence tolerance depends on the construct severity from the semantic-gap map:
| Construct class | Tolerance | Rationale |
|-----------------|-----------|----------|
| Decimal / fixed-point (`COMP-3`, `PIC 9 V9`) | **exact equality** at max scale | Money/regulatory: any drift is a defect |
| Integer (`COMP`) | exact equality + overflow check | Preserve PIC width semantics |
| Float (`REAL`/`DOUBLE`) | ULP-based: `max(1 ULP, 4*eps*|x|)` | IEEE-754 best practice |
| Mixed-mode arithmetic | differential test against reference implementation | Catch hidden promotions |

> For `financial`/`life_safety`, the decimal tolerance is **exact**; rounding-mode (banker's vs half-up) MUST be matched and asserted, not assumed.

## Test design checklist (per module)
- [ ] Capture representative input corpus (at minimum: zeros, negatives, max-scale, overflow boundaries, regulatory edge cases).
- [ ] Record golden-master outputs from the **current legacy system** before any change (immutable, versioned, hashed).
- [ ] Define the comparison harness with the tolerance model above.
- [ ] Add characterization tests for each branch/PERFORM/GOTO path mapped in the gap analysis.
- [ ] Add an equivalence regression gate in CI that blocks merge on diff.
- [ ] For IO modules, capture byte-level golden masters (incl. EBCDIC codepage) - not just logical records.
- [ ] For external calls (FFI), define contract tests asserting ABI, ownership, and error-code mapping.

## Procedure
1. **Determine** `oracle_feasibility` per module using the decision tree.
2. **Specify** the oracle type, corpus shape, tolerance, and the CI gate for each module.
3. **Link** every `critical`/`high` semantic gap to a specific test that would catch its divergence.
4. **Emit** the equivalence plan; the harness uses `gate_status` to permit/block the roadmap stage.

## Output (structured record)
```json
{
  "sub_skill": "sub-equivalence-verification",
  "version": "1.0",
  "module_plans": [
    {
      "module": "",
      "oracle_type": "existing_suite|golden_master|differential|property|none",
      "oracle_feasibility": "high|medium|low",
      "input_corpus": {"description":"", "size":0, "edge_cases_covered":[]},
      "tolerance": {"numeric_class":"", "rule":""},
      "ci_gate": {"blocks_merge":true, "tooling":""},
      "gaps_covered": ["<construct>@<module>"],
      "blocking": false
    }
  ],
  "global_golden_master": {"captured":false, "hash":"", "version":""},
  "gate_status": "pass|conditional|block",
  "block_reasons": []
}
```

## Quality Gate
Every oracle / tolerance decision is evidence-linked or marked as an explicit assumption (`cite_or_assume`).

- [ ] Every module has an `oracle_type`; `none` is allowed only with a `block_reasons` entry.
- [ ] Every `critical` semantic gap is referenced by at least one `gaps_covered` entry.
- [ ] Decimal-typed code in `financial`/`life_safety` uses exact equality, not float tolerance.
- [ ] `gate_status == block` halts the roadmap stage; `conditional` lists the conditions to clear.
- [ ] Golden-master capture is specified as occurring **before** any code change.

## References
- Characterization / golden-master testing framework in `SECOND-KNOWLEDGE-BRAIN.md`.
- Michael Feathers, "Working Effectively with Legacy Code" (characterization tests).
- IEEE-754 for ULP-based float comparison.
