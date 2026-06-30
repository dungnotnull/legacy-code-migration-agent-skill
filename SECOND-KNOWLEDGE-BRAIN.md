# SECOND-KNOWLEDGE-BRAIN.md - Legacy Code Migration (COBOL/Fortran -> Go/Rust)

> Self-improving domain knowledge base for `legacy-code-migration` (idea #203).
> Grown by `tools/knowledge_updater.py` (weekly cron). Existing entries are
> never deleted; new entries are de-duplicated by URL/DOI hash and appended.

## Core Concepts & Frameworks
### Strangler Fig pattern (Fowler)
Incremental replacement strategy that reduces big-bang migration risk. A
"strangler" facade intercepts calls and routes them progressively to the new
system, allowing piecewise cutover with rollback at each step.
- Ref: https://martinfowler.com/bliki/StranglerFigApplication.html

### Characterization / golden-master testing
Capture the legacy system's observable behavior as an immutable, versioned
reference (the "golden master") and diff new implementations against it. This
turns "does it behave the same?" into a checkable property when no spec exists.
- Ref: M. Feathers, "Working Effectively with Legacy Code" (Prentice Hall, 2004).

### Refactoring & design patterns (GoF)
Structured transformations to modernize architecture safely before / during
translation. Refactor to remove hazards (e.g. GOTO -> structured control flow)
*before* language translation to keep the equivalence surface small.

### Semantic-gap analysis (numeric/decimal, control flow)
Mapping legacy constructs to safe modern equivalents:
- COBOL `COMP-3` packed decimal -> Rust `rust_decimal` / Go `shopspring/decimal`
  (exact equality at max scale; never f64 for money).
- COBOL `GOTO` / `ALTER` -> restructure to structured control flow first.
- COBOL `EBCDIC` data -> explicit transcoding with recorded codepage.
- Fortran `COMMON` / `EQUIVALENCE` -> explicit structs / tagged unions.
- Fortran column-major arrays -> preserve indexing convention explicitly.

### Risk-based migration sequencing
Prioritize by `priority = w_r*risk + w_c*coupling + w_f*change_frequency` and
migrate in **risk-ascending** order (lowest-risk, frozen modules first) to build
the safety net, then move up the priority ladder only after each prior module's
equivalence tests pass.

## Key Research & References (seed - dated)
### [2026-06-18] StranglerFigApplication
- Authors: Martin Fowler
- Venue/Source: https://martinfowler.com/bliki/StranglerFigApplication.html (expert_opinion)
- Link: https://martinfowler.com/bliki/StranglerFigApplication.html
- Key finding: Incremental replacement via a facade reduces big-bang risk and enables per-step rollback.
- Relevance score: 0.95
<!--hash:a93c12b4f1e07a9e-->

### [2026-06-18] Working Effectively with Legacy Code
- Authors: Michael Feathers
- Venue/Source: Prentice Hall, 2004 (book/standard)
- Link: https://www.pearson.com/en-us/subject-catalog/p/working-effectively-with-legacy-code/P200000000267
- Key finding: Characterization tests pin legacy behavior before change; the "seam" concept isolates hard-to-test dependencies.
- Relevance score: 0.9
<!--hash:8f2b0c44e1d7a559-->

### [2026-06-18] IEEE/ICSME software-maintenance & migration literature
- Authors: -
- Venue/Source: https://www.computer.org/csdl/magazine/so (standard)
- Link: https://www.computer.org/csdl/magazine/so
- Key finding: Risk-based sequencing and migration cost models from software-maintenance research inform module prioritization.
- Relevance score: 0.7
<!--hash:4c1f8e2b9d7a30c1-->

### [2026-06-18] IEEE-754 floating-point standard
- Authors: IEEE
- Venue/Source: IEEE Std 754-2019 (standard)
- Link: https://standards.ieee.org/ieee/754/6210/
- Key finding: ULP-based comparison (`max(1 ULP, 4*eps*|x|)`) is the correct float-equivalence tolerance for migrated numerics.
- Relevance score: 0.65
<!--hash:1b9e0c7d3a4f25e8-->

### [2026-06-18] Rust language safety model
- Authors: Rust Project
- Venue/Source: https://doc.rust-lang.org/book/ (standard)
- Link: https://doc.rust-lang.org/book/
- Key finding: Ownership/borrowing and `Result`-based error handling map cleanly onto safe equivalents for legacy FFI and IO error codes.
- Relevance score: 0.7
<!--hash:7d2c91b04e6f5a8c-->

The crawl pipeline (`tools/knowledge_updater.py`) will append further entries
above this line, ranked by recency x relevance and de-duplicated by hash.

## State-of-the-Art Methods & Tools
- Apply the frameworks above as the scoring backbone.
- Prefer the highest available evidence tier
  (systematic review > meta-analysis > RCT/standard > expert opinion > blog).
- Refresh trend-sensitive figures (tool versions, transpiler maturity,
  benchmark numbers) at analysis time via WebSearch; otherwise disclose
  degraded (offline-knowledge) mode.

## Authoritative Data Sources
| Source | Why it matters |
|--------|----------------|
| [Martin Fowler / refactoring.com](https://martinfowler.com/) | Strangler fig and migration patterns. |
| [IEEE Software / ICSME](https://www.computer.org/csdl/magazine/so) | Software-maintenance and migration research. |
| [Rust / Go official docs](https://doc.rust-lang.org/) | Target-language idioms and safety guarantees. |
| [GnuCOBOL / Fortran standards](https://gnucobol.sourceforge.io/) | Legacy-language semantics references. |
| [arXiv cs.SE (code translation)](https://arxiv.org/list/cs.SE/recent) | LLM code-translation research. |

## Analytical Frameworks (used for scoring)
- **Strangler Fig pattern (Fowler)**
- **Characterization / golden-master testing**
- **Refactoring & design patterns (GoF)**
- **Semantic-gap analysis (numeric/decimal, control flow)**
- **Risk-based migration sequencing**

Scoring dimensions derived from these frameworks: Behavior-preservation risk,
Strategy fit, Test coverage/verifiability, Incremental delivery,
Dependency/coupling risk, Maintainability gain.

## Self-Update Protocol
- **Crawl sources:** ArXiv (cs.SE, cs.PL) via the Atom API + the authoritative
  domain sources above.
- **Search queries:**
  - `COBOL to modern language migration 2026`
  - `code translation correctness verification LLM`
  - `strangler fig modernization case study`
  - `decimal fixed point semantics migration`
- **Frequency:** weekly (cron). See `tools/README.md`.
- **Append format:** `### [YYYY-MM-DD] <title>` with Authors, Venue/Source, Link,
  Key finding, Relevance score (0-1), Source-hash (dedupe as `<!--hash:...-->`).
- **Dedupe:** skip entries whose URL/DOI hash already exists in the brain.

## Knowledge Update Log
- **2026-06-18** - Knowledge brain v1 seeded with core frameworks, sources,
  crawl config and 5 foundational dated/hashed references for idea #203.
  Awaiting first scheduled live crawl (graceful degradation in place).
