# tests/ - validation for `legacy-code-migration`

Two complementary layers:

## 1. Scenario specs - `test-scenarios.md`
12 harness scenarios (5 canonical + 7 adversarial / edge-case) that document the
expected behavior of the LLM skill harness and the gate each scenario is meant to
enforce. These are human-readable contract specs for the skill's behavior.

## 2. Executable tests - `test_skill_structure.py`, `test_knowledge_updater.py`
Automated, **offline** (no network, no model) tests that guard the skill's
documented contract and the knowledge-pipeline implementation.

- `test_skill_structure.py` - validates frontmatter, required sections, scoring
  weight disclosure, construct catalog presence, rollback contract, brain seed
  entries, Python compile, and phase-completion in the tracking file.
- `test_knowledge_updater.py` - unit tests for URL hashing, relevance scoring,
  ArXiv Atom parsing (incl. malformed XML), de-duplication, min-relevance
  threshold, atomic append, history preservation, dry-run no-write, and the CLI
  `--list-keywords` path.

## Run
```bash
pytest tests/ -q
```
No external model run, no network pull, no model training is required or
performed - by design, these tests validate the artifact contract so the skill
is production-ready before any live crawl.
