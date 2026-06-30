---
name: legacy-code-migration__sub-semantic-gap-mapper
description: Sub-skill of legacy-code-migration - Map risky legacy constructs to target-language equivalents and flag correctness hazards with severity and verification need.
---

## Purpose
Enumerate the concrete semantic gaps between the source dialect and the target language, classify each by hazard severity, and prescribe a target-language idiom plus an equivalence-verification requirement. This is the construct-level evidence that backs the `behavior_preservation_risk` and `test_coverage_verifiability` scores. **No construct may be listed without a target idiom or a "needs human review" flag.**

## Inputs
- `profile` and `hazard_prescreen` from `sub-codebase-intake`.
- `module_inventory` (to map constructs to modules).
- Relevant entries from `SECOND-KNOWLEDGE-BRAIN.md` (numeric semantics, control-flow).

## Construct catalog (seed; expand via knowledge brain)
Hazard severity: `critical` (silent numeric/logic divergence), `high` (likely divergence without care), `medium` (semantic shift but detectable), `low` (idiomatic difference, no behavioral risk).

### COBOL -> Go / Rust
| Construct | Hazard | Target idiom | Severity | Verify via |
|-----------|--------|--------------|---------|------------|
| `COMP-3` packed decimal | Rounding/truncation differs from binary float | Rust `rust_decimal`/`bigdecimal`; Go `shopspring/decimal` | critical | Golden-master numeric equality at max scale |
| `COMPUTATIONAL/COMP` binary | Integer overflow vs COBOL fixed width | Checked `i64`/`u64`; document original PIC width | high | Boundary & overflow tests |
| `PIC 9(n)V9(m)` fixed-point | Float repr error if mapped to f64 | Fixed-point / decimal crate; preserve scale | critical | Property test over the value domain |
| `PERFORM THRU` / `PERFORM VARYING` | Range-based control flow incl. inclusive endpoint | `for` with explicit inclusive bound; do NOT fold endpoints | medium | Characterization tests on loop bounds |
| `GO TO` / `ALTER` | Unstructured jumps; ALTER mutates target at runtime | Restructure to structured control flow first (refactor), THEN translate | high | Control-flow equivalence tests; AST diff |
| `REDEFINES` | Memory overlay / reinterpretation | Explicit tagged union / `enum`; never `transmute` | high | Layout & value tests |
| `OCCURS DEPENDING ON` | Variable-length records | `Vec`/slice with length contract | high | Record-length golden master |
| `88-level conditions` | Named condition variables | `const bool` / enum; preserve evaluation order | low | Behavior tests |
| File status codes / `FILE STATUS` | IO error semantics differ | Explicit `Result`/error mapping table | medium | IO error matrix tests |
| `INSPECT TALLYING`/`CONVERTING` | String semantics (case, count) | Explicit byte/char iteration; document EBCDIC vs UTF-8 | medium | String round-trip tests |
| `EBCDIC` data | Byte-level charset divergence | Transcode explicitly; record codepage | critical | Byte-level golden master |
| `CALL` to external COBOL/C | ABI & calling-convention risk | FFI with explicit marshalling + ownership model | high | FFI contract tests |

### Fortran -> Go / Rust
| Construct | Hazard | Target idiom | Severity | Verify via |
|-----------|--------|--------------|---------|------------|
| `COMMON` blocks | Implicit global aliasing & alignment | Explicit module structs; pass by reference | high | Layout & aliasing tests |
| `EQUIVALENCE` | Type-punning / aliasing | Explicit tagged union; never `union` reinterpret in safe Rust | high | Value-equality tests |
| Implicit typing (`I-N` rule) | Silent type inference surprises | Explicit types on every binding | medium | Type-check diff |
| `REAL` vs `DOUBLE PRECISION` | Precision loss | Map to explicit `f32`/`f64`; preserve kind | high | ULP tolerance tests |
| Fixed-form columns | Column-sensitive parsing | Normalize first; flag linesplit hazards | medium | Line-position golden master |
| `ENTRY` points | Multiple entry points | Split into named functions | high | Call-graph equivalence |
| `GOTO` / computed/arithmetic `GOTO` | Unstructured jumps | Structured control-flow refactor first | high | Control-flow equivalence |
| `SAVE` variables | Persistent local state | Explicit `static`/module state; thread-safety note | medium | State-retention tests |
| Array column-major order | Indexing/iteration order diverges from row-major targets | Preserve indexing convention explicitly; document | high | Index-equivalence tests |
| `EXTERNAL` / pass-by-reference | ABI & aliasing | Explicit references with aliasing rules | high | Alias tests |
| `NAMELIST` I/O | Format-specific serialization | Custom serde; preserve field order | medium | I/O round-trip tests |

## Procedure
1. **Scan** each module against the catalog above (and any newer entries from the knowledge brain). For COBOL, grep tokens: `COMP-3`, `REDEFINES`, `OCCURS ... DEPENDING`, `PERFORM THRU`, `GO TO`, `ALTER`, `FILE STATUS`. For Fortran: `COMMON`, `EQUIVALENCE`, `ENTRY`, `GOTO`, `SAVE`, `NAMELIST`, implicit-typing in `I-N`.
2. **Classify** each hit with `hazard`, `target_idiom`, `severity`, `verify_via`.
3. **Aggregate** to module-level `gap_load` = count of critical*3 + high*2 + medium*1 (low excluded), normalized by module LOC.
4. **Prescribe** a translation note for each critical/high gap; mark `needs_human_review = true` where no safe mechanical idiom exists (e.g. `ALTER`-mutated `GOTO`).
5. **Link** each gap to the `verify_via` requirement that `sub-equivalence-verification` must fulfill.

## Output (structured record)
```json
{
  "sub_skill": "sub-semantic-gap-mapper",
  "version": "1.0",
  "gaps": [
    {
      "module": "",
      "construct": "",
      "source_dialect": "",
      "hazard": "",
      "target_idiom": "",
      "severity": "critical|high|medium|low",
      "verify_via": "",
      "needs_human_review": false,
      "cite_or_assume": ""
    }
  ],
  "module_gap_load": [{"module":"", "gap_load":0.0, "critical_count":0, "high_count":0}],
  "unmapped_constructs": []
}
```

## Quality Gate
- [ ] Every catalogued hit has a `target_idiom` OR `needs_human_review = true`.
- [ ] No `critical` gap is left without a `verify_via` entry.
- [ ] `unmapped_constructs` is explicitly listed (never silently empty when hits exist).
- [ ] Each gap has a `cite_or_assume` (knowledge-brain entry or `ASSUMPTION:`).
- [ ] `module_gap_load` is computed by the documented formula.

## References
- Semantic-gap analysis framework in `SECOND-KNOWLEDGE-BRAIN.md`.
- GnuCOBOL docs (COBOL semantics), Fortran standards (kind/type semantics).
- Rust/Go official docs for target idioms & safety guarantees.
