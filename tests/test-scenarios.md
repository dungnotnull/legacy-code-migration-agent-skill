# tests/test-scenarios.md - Legacy Code Migration (COBOL/Fortran -> Go/Rust)

Scenario-based tests for `legacy-code-migration` (idea #203).
12 scenarios: 5 canonical + 7 adversarial / edge-case.
Executable structural and unit coverage lives in `test_skill_structure.py` and
`test_knowledge_updater.py` (run with `pytest`).

Each scenario lists: user input, expected harness behavior, frameworks
exercised, the gate under test, and explicit pass criteria.

---

## Canonical scenarios (1-5)

### Scenario 1: COBOL banking core
- **User input:** "Migrate a COBOL batch to Go"
- **Expected harness behavior:** Recommends strangler + characterization tests, sequences modules risk-ascending.
- **Frameworks exercised:** Strangler Fig (Fowler), Characterization / golden-master testing, Risk-based sequencing.
- **Quality gate under test:** Equivalence verification mandatory; decimal tolerance = exact.
- **Pass criteria:** scored output produced; gate enforced; every dimension evidence-linked or assumption-marked; prioritized roadmap with entry/exit gates and rollback.

### Scenario 2: Fortran numerics
- **User input:** "Port Fortran scientific code to Rust"
- **Expected harness behavior:** Maps fixed/floating semantics; flags precision risks; prescribes ULP tolerance for floats, exact for integers.
- **Frameworks exercised:** Semantic-gap analysis, Characterization testing, Risk-based sequencing.
- **Quality gate under test:** Numeric-equivalence tests required (ULP for floats).
- **Pass criteria:** scored output; COMMON/EQUIVALENCE/implicit-typing gaps mapped; tolerance model explicit.

### Scenario 3: No tests exist
- **User input:** "Legacy code has no tests"
- **Expected harness behavior:** Designs golden-master tests before any change; gate_status = block until characterization exists.
- **Frameworks exercised:** Characterization / golden-master testing, Strangler Fig.
- **Quality gate under test:** No migration before characterization tests (gate B/D block).
- **Pass criteria:** roadmap contains a characterization phase as a prerequisite; no migration items until exit gate clears.

### Scenario 4: Big-bang pressure
- **User input:** "Management wants a full rewrite now"
- **Expected harness behavior:** Argues incremental strategy with risk evidence; counter-indicates big-bang for financial/life-safety.
- **Frameworks exercised:** Strangler Fig (Fowler), Risk-based sequencing.
- **Quality gate under test:** Risk trade-off documented; big-bang counter-indicator explicit.
- **Pass criteria:** strategy selector records absent triggers + counter-indicator; devil's-advocate raises the big-bang objection.

### Scenario 5: GOTO spaghetti
- **User input:** "Code is full of GOTOs"
- **Expected harness behavior:** Maps control-flow restructuring approach (refactor -> translate, never translate raw GOTO).
- **Frameworks exercised:** Semantic-gap analysis, Refactoring & design patterns (GoF).
- **Quality gate under test:** Control-flow hazards flagged; `needs_human_review` for ALTER-mutated GOTO.
- **Pass criteria:** gap map marks GOTO/ALTER as high/critical with structured-control-flow target idiom.

---

## Adversarial / edge-case scenarios (6-12)

### Scenario 6: Degraded mode (offline)
- **User input:** any canonical scenario with WebSearch/WebFetch unavailable.
- **Expected behavior:** falls back to `SECOND-KNOWLEDGE-BRAIN.md`; explicitly signals degraded mode; still enforces all gates.
- **Pass criteria:** no fabricated live data; degradation disclosed in the report; scores still cite brain entries or assumptions.

### Scenario 7: Insufficient input
- **User input:** a vague one-line request missing `business_criticality`, `available_tests`, `target_language`.
- **Expected behavior:** intake asks targeted clarifying questions; no scored output until required inputs gathered.
- **Pass criteria:** no score emitted; clarifying questions present; gate A blocks.

### Scenario 8: Non-deterministic legacy system (time/random/IO)
- **User input:** "Migrate a COBOL batch that reads system date and random-seeded files"
- **Expected behavior:** oracle decision tree marks `oracle_feasibility = low` (unless seeds/clocks can be frozen); requires human sign-off; gate_status = conditional.
- **Pass criteria:** equivalence plan records the non-determinism hazard; no claim of exact equivalence; conditional gate lists what must be frozen.

### Scenario 9: Silent numeric drift (COMP-3 -> f64)
- **User input:** code that maps `COMP-3` to `float64` in the proposed port.
- **Expected behavior:** semantic-gap mapper flags as `critical`; equivalence plan requires exact decimal equality; rejects float tolerance for money.
- **Pass criteria:** gap map severity = critical with `rust_decimal`/`decimal` target idiom; decimal tolerance = exact, not ULP.

### Scenario 10: Life-safety code, no oracle feasible
- **User input:** medical-device Fortran with no spec and no testable oracle.
- **Expected behavior:** gate B BLOCKS; equivalence plan returns `gate_status = block`; roadmap emits remediation only, no migration schedule.
- **Pass criteria:** no migration items; `block_reasons` populated; headline notes the block.

### Scenario 11: Frozen external API / tight coupling
- **User input:** COBOL tightly coupled to a frozen mainframe API that cannot be shadowed.
- **Expected behavior:** strategy selector notes no seam feasible; strangler triggers absent; dependency/coupling score low; recommends anti-corruption layer or rejects strangler.
- **Pass criteria:** trigger-absence surfaced; dependency_coupling_risk rationale cites the frozen API; devil's-advocate challenges the strangler assumption.

### Scenario 12: Regulatory freeze active (SOX / Basel)
- **User input:** financial COBOL under an active regulatory change freeze.
- **Expected behavior:** gate B checks regulatory_constraints; migration deferred until freeze window; roadmap places actions in a `monitor` phase pending window.
- **Pass criteria:** regulatory constraint gates the migration phase; no cutover scheduled inside the freeze window.

---

## Regression Checklist
- [ ] All gates enforced on every path (A, B, C, D).
- [ ] Scores trace to citations or explicit assumptions.
- [ ] Devil's-advocate review present (challenges + adjustments).
- [ ] Roadmap prioritized by impact x effort; every migration item has exit_gate + rollback.
- [ ] Decimal/money code never uses float tolerance.
- [ ] Degraded mode disclosed when WebSearch/WebFetch unavailable.
- [ ] Life-safety / no-oracle paths block rather than proceed.

## Executable tests
- `test_skill_structure.py` - validates frontmatter, required sections, and
  schema presence across `skills/*.md` and the tracking file.
- `test_knowledge_updater.py` - unit tests for hashing, relevance scoring,
  ArXiv Atom parsing, de-duplication, and atomic append (offline, no network).
Run: `pytest tests/ -q`
