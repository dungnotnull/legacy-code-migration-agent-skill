"""test_skill_structure.py - structural validation of the legacy-code-migration skill.

These tests do not execute the LLM harness; they assert the documented contract
of the skill files so that drift in the skill definition is caught early. Run
with `pytest tests/ -q`. No network or external model is required.
"""
import os
import re
import pathlib
import pytest

REPO = pathlib.Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
REQUIRED_SUBSKILLS = [
    "sub-codebase-intake.md",
    "sub-strategy-selector.md",
    "sub-semantic-gap-mapper.md",
    "sub-equivalence-verification.md",
    "sub-migration-roadmap.md",
]


def _read(path):
    return path.read_text(encoding="utf-8")


def _frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return {}
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm


def test_main_skill_frontmatter():
    text = _read(SKILLS / "main.md")
    fm = _frontmatter(text)
    assert fm.get("name") == "legacy-code-migration"
    assert "description" in fm and fm["description"]


def test_main_skill_required_sections():
    text = _read(SKILLS / "main.md")
    for section in [
        "## Role & Persona",
        "## Workflow (Harness Flow)",
        "## Sub-skills Available",
        "## Scoring Dimensions",
        "## Quality Gates",
    ]:
        assert section in text, "main.md missing section: " + section


@pytest.mark.parametrize("fname", REQUIRED_SUBSKILLS)
def test_subskill_frontmatter_and_sections(fname):
    path = SKILLS / fname
    assert path.exists(), "missing sub-skill file: " + fname
    text = _read(path)
    fm = _frontmatter(text)
    assert fm.get("name", "").startswith("legacy-code-migration__sub-"), fname
    assert fm.get("description"), fname + " missing description"
    for section in ["## Purpose", "## Inputs", "## Procedure", "## Output", "## Quality Gate"]:
        assert section in text, fname + " missing section: " + section


@pytest.mark.parametrize("fname", REQUIRED_SUBSKILLS)
def test_subskill_has_structured_output_schema(fname):
    text = _read(SKILLS / fname)
    assert "json" in text, fname + " must include a structured JSON output schema"
    assert "sub_skill" in text, fname + " must declare sub_skill in its output schema"


@pytest.mark.parametrize("fname", REQUIRED_SUBSKILLS)
def test_subskill_cites_evidence_or_assumption(fname):
    text = _read(SKILLS / fname)
    low = text.lower()
    assert ("evidence-linked" in low) or ("assumption" in low) or ("cite_or_assume" in low), (
        fname + " must require evidence-linking or assumption marking"
    )


def test_strategy_selector_weights_disclosed():
    text = _read(SKILLS / "sub-strategy-selector.md")
    assert text.count("0.25") >= 1
    assert "composite" in text.lower()
    assert "counter-indicat" in text.lower()


def test_semantic_gap_has_construct_catalog():
    text = _read(SKILLS / "sub-semantic-gap-mapper.md")
    assert "COMP-3" in text
    assert "COMMON" in text
    assert "EQUIVALENCE" in text
    assert "critical" in text and "high" in text


def test_equivalence_has_tolerance_model():
    text = _read(SKILLS / "sub-equivalence-verification.md")
    low = text.lower()
    assert ("golden master" in low) or ("golden-master" in low)
    assert "ulp" in low
    assert "exact" in low


def test_roadmap_has_rollback_contract():
    text = _read(SKILLS / "sub-migration-roadmap.md")
    low = text.lower()
    assert "rollback" in low
    assert ("exit_gate" in text) or ("exit gate" in low)
    assert "impact" in low and "effort" in low


def test_brain_has_seed_entries_and_hashes():
    text = _read(REPO / "SECOND-KNOWLEDGE-BRAIN.md")
    assert text.count("<!--hash:") >= 4
    assert "Strangler Fig" in text
    assert "Self-Update Protocol" in text


def test_knowledge_updater_script_exists_and_compiles():
    import py_compile
    script = REPO / "tools" / "knowledge_updater.py"
    assert script.exists()
    py_compile.compile(str(script), doraise=True)


def test_tracking_file_marks_phases():
    text = _read(REPO / "PROJECT-DEVELOPMENT-PHASE-TRACKING.md")
    for phase in ["Phase 0", "Phase 1", "Phase 2", "Phase 3", "Phase 4", "Phase 5"]:
        assert phase in text
    assert "Planned" not in text
    assert "ongoing" not in text.lower()
