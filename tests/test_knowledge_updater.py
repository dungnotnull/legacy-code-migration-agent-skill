"""test_knowledge_updater.py - offline unit tests for tools/knowledge_updater.py.

No network access is required. These tests exercise hashing, relevance scoring,
ArXiv Atom parsing, de-duplication, and the atomic-append path against temp
copies of the brain. Run with `pytest tests/ -q`.
"""
import datetime as dt
import importlib.util
import os
import pathlib
import shutil
import tempfile

import pytest

REPO = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = REPO / "tools" / "knowledge_updater.py"
BRAIN = REPO / "SECOND-KNOWLEDGE-BRAIN.md"


def _load_module():
    import sys
    spec = importlib.util.spec_from_file_location("knowledge_updater", str(SCRIPT))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["knowledge_updater"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def ku():
    return _load_module()


def test_url_hash_is_stable_and_short(ku):
    h = ku.url_hash("https://arxiv.org/abs/2401.00001")
    assert isinstance(h, str)
    assert len(h) == 16
    assert all(c in "0123456789abcdef" for c in h)
    assert ku.url_hash("HTTPS://arxiv.org/abs/2401.00001 ") == h  # case/space insensitive


def test_relevance_score_bounds(ku):
    assert ku.relevance_score("", "") == 0.0
    score = ku.relevance_score("COBOL migration to Rust", "legacy strangler fig")
    assert 0.0 < score <= 1.0
    # round-trip precision
    assert isinstance(score, float)


def test_existing_hashes_extracts_all(ku):
    text = "noise <!--hash:abcdef0123456789--> more <!--hash:fedcba9876543210--> end"
    got = ku.existing_hashes(text)
    assert got == {"abcdef0123456789", "fedcba9876543210"}


def test_parse_arxiv_atom(ku):
    atom = (
        "<?xml version='1.0' encoding='UTF-8'?>"
        "<feed xmlns='http://www.w3.org/2005/Atom'>"
        "<entry>"
        "  <id>http://arxiv.org/abs/2401.00001v1</id>"
        "  <title>COBOL Migration with Strangler Fig</title>"
        "  <summary>A study of legacy COBOL migration to modern languages.</summary>"
        "  <published>2026-01-02T00:00:00Z</published>"
        "  <author><name>Alice</name></author>"
        "  <author><name>Bob</name></author>"
        "</entry>"
        "<entry><id>http://arxiv.org/abs/2401.00002v1</id>"
        "  <title>Unrelated quantum paper</title>"
        "  <summary>Quantum entanglement topics.</summary>"
        "  <published>2026-03-04T00:00:00Z</published>"
        "</entry>"
        "</feed>"
    ).encode("utf-8")
    entries = ku._parse_arxiv_atom(atom)
    assert len(entries) == 2
    e = entries[0]
    assert e.title == "COBOL Migration with Strangler Fig"
    assert e.url == "http://arxiv.org/abs/2401.00001v1"
    assert e.date == "2026-01-02"
    assert "Alice" in e.authors and "Bob" in e.authors
    assert e.hash and len(e.hash) == 16
    assert e.relevance > 0.0
    # the unrelated paper still parses but has low relevance
    assert entries[1].relevance < e.relevance


def test_parse_arxiv_atom_bad_xml(ku):
    assert ku._parse_arxiv_atom(b"not xml at all") == []


def _make_entry(ku, url, title, abstract, rel=None):
    e = ku.Entry(title=title, authors="-", date=dt.date.today().isoformat(),
                 url=url, abstract=abstract, source="arxiv", source_tier="preprint")
    e.relevance = rel if rel is not None else ku.relevance_score(title, abstract)
    e.hash = ku.url_hash(url)
    return e


def test_append_entries_dedup_and_threshold(ku, tmp_path):
    brain = tmp_path / "brain.md"
    seed = "existing <!--hash:%s--> text\n" % ku.url_hash("https://x")
    brain.write_text(seed, encoding="utf-8")
    dup = _make_entry(ku, "https://x", "dup", "should be skipped")
    fresh = _make_entry(ku, "https://y", "fresh cobol migration", "legacy strangler")
    lowrel = _make_entry(ku, "https://z", "zzz", "nothing relevant here", rel=0.0)
    n = ku.append_entries([dup, fresh, lowrel], str(brain), min_relevance=0.05, dry_run=False)
    assert n == 1
    out = brain.read_text(encoding="utf-8")
    assert "https://y" in out
    assert "https://x" not in out.replace(seed, "")  # dup url not re-added as new entry
    assert ku.url_hash("https://z") not in out.replace(seed, "")


def test_append_entries_dry_run_no_write(ku, tmp_path):
    brain = tmp_path / "brain.md"
    original = "seed <!--hash:0123456789abcdef-->\n"
    brain.write_text(original, encoding="utf-8")
    fresh = _make_entry(ku, "https://new", "cobol migration", "legacy strangler decimal")
    n = ku.append_entries([fresh], str(brain), min_relevance=0.05, dry_run=True)
    assert n == 1
    assert brain.read_text(encoding="utf-8") == original


def test_append_entries_missing_brain(ku, tmp_path):
    assert ku.append_entries([], str(tmp_path / "nope.md"), 0.05, False) == 0


def test_append_entries_atomic_preserves_history(ku, tmp_path):
    brain = tmp_path / "brain.md"
    brain.write_text("LINE1\nLINE2\n", encoding="utf-8")
    fresh = _make_entry(ku, "https://new", "cobol migration to rust", "legacy strangler decimal fixed point")
    ku.append_entries([fresh], str(brain), 0.05, False)
    out = brain.read_text(encoding="utf-8")
    assert "LINE1" in out and "LINE2" in out  # history preserved
    assert "<!--hash:" in out
    assert fresh.hash in out


def test_entry_to_markdown_format(ku):
    e = _make_entry(ku, "https://arxiv.org/abs/1234.5678", "Title", "Abstract text here", rel=0.42)
    md = e.to_markdown()
    assert "### [" in md
    assert "Title" in md
    assert "Relevance score: 0.42" in md
    assert ("<!--hash:%s-->" % e.hash) in md


def test_cli_list_keywords(ku):
    import io
    from contextlib import redirect_stdout
    buf = io.StringIO()
    rc = ku.main(["--list-keywords"])
    assert rc == 0


def test_cli_dry_run_offline(ku, tmp_path, capsys):
    # No network: fetch_arxiv swallows errors and returns []; dry-run must not write.
    brain = tmp_path / "brain.md"
    brain.write_text("seed\n", encoding="utf-8")
    rc = ku.main(["--dry-run", "--no-crawl4ai", "--brain", str(brain), "--timeout", "1"])
    assert rc == 0
    assert brain.read_text(encoding="utf-8") == "seed\n"
