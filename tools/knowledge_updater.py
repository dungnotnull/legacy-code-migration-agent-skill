#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
knowledge_updater.py - self-improving knowledge pipeline for the
`legacy-code-migration` skill (idea #203, COBOL/Fortran -> Go/Rust).

Pipeline
========
1. ArXiv Atom API (export.arxiv.org/api/query) for cs.SE / cs.PL - free, no key.
2. Optional crawl4ai fetch of authoritative domain HTML sources.
3. Parse each item into: title, authors, date, url/doi, abstract, source_tier.
4. Relevance-score against the domain keyword set.
5. De-duplicate against existing hashes embedded in SECOND-KNOWLEDGE-BRAIN.md.
6. Append scored, date-stamped entries atomically (temp file + os.replace).

Design notes
------------
- Core fetcher uses only the Python standard library (urllib + xml.etree) so
  the pipeline works in minimal environments. `crawl4ai` is an *optional* extra
  for HTML domain sources; when absent the tool degrades gracefully.
- Network or parse errors are logged and never crash the run: the existing
  knowledge brain stays valid and the skill keeps operating from it. This is
  the documented graceful-degradation contract.
- ArXiv requests are rate-limited to >=3 seconds apart per their API etiquette.
- All file mutation is atomic (write temp + os.replace) and guarded by a
  lockfile so concurrent cron invocations do not corrupt the brain.

Run
---
    python tools/knowledge_updater.py                 # one crawl, append
    python tools/knowledge_updater.py --dry-run       # score, do not write
    python tools/knowledge_updater.py --max-entries 20
    python tools/knowledge_updater.py --since-days 365
    python tools/knowledge_updater.py --no-crawl4ai   # disable HTML sources

Exit codes: 0 on success (incl. degraded/no-network), 1 on usage error.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import logging
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field, asdict
from typing import Iterable

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
BRAIN = os.environ.get("LCM_BRAIN_PATH", os.path.join(REPO_ROOT, "SECOND-KNOWLEDGE-BRAIN.md"))
LOCKFILE = os.environ.get("LCM_LOCKFILE", os.path.join(HERE, ".knowledge_updater.lock"))
LOG_FILE = os.environ.get("LCM_LOG_FILE", os.path.join(HERE, "knowledge_updater.log"))

ARXIV_ENDPOINT = "http://export.arxiv.org/api/query"
ARXIV_CATEGORIES = ["cs.SE", "cs.PL"]
ARXIV_RATE_LIMIT_SEC = 3.0  # arXiv API etiquette: >=3s between requests
ARXIV_USER_AGENT = "legacy-code-migration-knowledge-updater/1.0 (mailto:none@example.com)"

DOMAIN_SOURCES = [
    "https://martinfowler.com/bliki/StranglerFigApplication.html",
    "https://www.computer.org/csdl/magazine/so",
    "https://doc.rust-lang.org/book/",
    "https://gnucobol.sourceforge.io/",
    "https://arxiv.org/list/cs.SE/recent",
]

SEARCH_QUERIES = [
    "COBOL to modern language migration 2026",
    "code translation correctness verification LLM",
    "strangler fig modernization case study",
    "decimal fixed point semantics migration",
]

# Keyword tokens used for relevance scoring (lower-cased, alpha only).
RELEVANCE_KEYWORDS = [
    "cobol", "fortran", "migration", "modernization", "strangler",
    "transpilation", "transpile", "rewrite", "legacy", "decimal",
    "fixed", "point", "verification", "equivalence", "golden", "master",
    "characterization", "goto", "control", "flow", "llm", "translation",
    "semantics", "rust", "golang",
]

HASH_TAG_RE = re.compile(r"<!--hash:([0-9a-f]{16})-->")
ARXIV_ID_RE = re.compile(r"(arXiv:\d{4}\.\d{4,5}(v\d+)?)")
ATOM_NS = {"a": "http://www.w3.org/2005/Atom"}

log = logging.getLogger("knowledge_updater")


# --------------------------------------------------------------------------- #
# Data model
# --------------------------------------------------------------------------- #
@dataclass
class Entry:
    title: str
    authors: str
    date: str
    url: str
    abstract: str
    source: str            # "arxiv" / domain URL
    source_tier: str = "preprint"  # arxiv -> preprint; domain -> varies
    relevance: float = 0.0
    hash: str = field(default="", repr=False)

    def to_markdown(self) -> str:
        return (
            f"\n### [{dt.date.today().isoformat()}] {self.title}\n"
            f"- Authors: {self.authors or '-'}\n"
            f"- Venue/Source: {self.source} ({self.source_tier})\n"
            f"- Link: {self.url}\n"
            f"- Key finding: {(self.abstract or '').strip()[:300]}\n"
            f"- Relevance score: {self.relevance}\n"
            f"<!--hash:{self.hash}-->\n"
        )


# --------------------------------------------------------------------------- #
# Hashing & de-duplication
# --------------------------------------------------------------------------- #
def url_hash(url: str) -> str:
    return hashlib.sha256(url.strip().lower().encode("utf-8")).hexdigest()[:16]


def existing_hashes(text: str) -> set:
    return set(HASH_TAG_RE.findall(text))


# --------------------------------------------------------------------------- #
# Relevance scoring
# --------------------------------------------------------------------------- #
def relevance_score(title: str, abstract: str) -> float:
    """Token-overlap relevance in [0,1]; 0 when no keyword matches."""
    blob = (title + " " + abstract).lower()
    tokens = re.findall(r"[a-z]+", blob)
    if not tokens:
        return 0.0
    token_set = set(tokens)
    hits = sum(1 for kw in RELEVANCE_KEYWORDS if kw in token_set)
    denom = max(1, len(RELEVANCE_KEYWORDS))
    return round(min(1.0, hits / denom), 3)


# --------------------------------------------------------------------------- #
# ArXiv fetcher (standard library only)
# --------------------------------------------------------------------------- #
def _arxiv_request(url: str, timeout: float) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": ARXIV_USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _parse_arxiv_atom(xml_bytes: bytes) -> list:
    """Parse ArXiv Atom feed into Entry records (no network)."""
    entries = []
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError as exc:
        log.warning("arxiv atom parse failed: %s", exc)
        return entries
    for el in root.findall("a:entry", ATOM_NS):
        title_el = el.find("a:title", ATOM_NS)
        summary_el = el.find("a:summary", ATOM_NS)
        published_el = el.find("a:published", ATOM_NS)
        id_el = el.find("a:id", ATOM_NS)
        if id_el is None or id_el.text is None:
            continue
        url = id_el.text.strip()
        title = (title_el.text or "").strip().replace("\n", " ") if title_el is not None else url
        summary = (summary_el.text or "").strip() if summary_el is not None else ""
        published = (published_el.text or "")[:10] if published_el is not None else dt.date.today().isoformat()
        authors = []
        for a in el.findall("a:author", ATOM_NS):
            name = a.find("a:name", ATOM_NS)
            if name is not None and name.text:
                authors.append(name.text.strip())
        entry = Entry(
            title=title,
            authors=", ".join(authors[:5]) or "-",
            date=published,
            url=url,
            abstract=summary,
            source="arxiv",
            source_tier="preprint",
        )
        entry.relevance = relevance_score(entry.title, entry.abstract)
        entry.hash = url_hash(entry.url)
        entries.append(entry)
    return entries


def fetch_arxiv(since: dt.date, max_per_category: int, timeout: float) -> list:
    """Query ArXiv for each configured category; return scored Entry list."""
    entries = []
    for cat in ARXIV_CATEGORIES:
        # search_query=cat:cs.SE plus domain keywords to bias relevance.
        kw_clause = " OR ".join(f"abs:{urllib.parse.quote(k)}" for k in ["migration", "legacy", "transpilation", "code translation"])
        query = f"cat:{cat} AND ({kw_clause})"
        params = {
            "search_query": query,
            "start": "0",
            "max_results": str(max_per_category),
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        }
        url = f"{ARXIV_ENDPOINT}?{urllib.parse.urlencode(params)}"
        try:
            log.info("arxiv fetch %s -> %s", cat, url)
            data = _arxiv_request(url, timeout)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            log.warning("arxiv fetch failed for %s: %s (degraded mode)", cat, exc)
            continue
        for e in _parse_arxiv_atom(data):
            try:
                pub = dt.date.fromisoformat(e.date)
            except ValueError:
                pub = dt.date.today()
            if since and pub < since:
                continue
            entries.append(e)
        time.sleep(ARXIV_RATE_LIMIT_SEC)  # arXiv etiquette
    return entries


# --------------------------------------------------------------------------- #
# Optional crawl4ai HTML fetcher
# --------------------------------------------------------------------------- #
def fetch_domain_html(timeout: float, enabled: bool) -> list:
    """Fetch authoritative HTML sources via crawl4ai when available."""
    if not enabled:
        log.info("crawl4ai disabled; skipping HTML domain sources.")
        return []
    try:
        from crawl4ai import AsyncWebCrawler  # type: ignore
    except Exception as exc:  # pragma: no cover - depends on optional dep
        log.info("crawl4ai unavailable (%s); skipping HTML domain sources.", exc)
        return []
    import asyncio

    async def _run():
        out = []
        async with AsyncWebCrawler() as crawler:
            for src in DOMAIN_SOURCES:
                try:
                    res = await crawler.arun(url=src)
                    md = getattr(res, "markdown", "") or ""
                except Exception as exc:  # pragma: no cover
                    log.warning("crawl4ai %s failed: %s", src, exc)
                    continue
                if not md:
                    continue
                entry = Entry(
                    title=f"Update from {src}",
                    authors="-",
                    date=dt.date.today().isoformat(),
                    url=src,
                    abstract=md[:500],
                    source=src,
                    source_tier="blog",
                )
                entry.relevance = relevance_score(entry.title, entry.abstract)
                entry.hash = url_hash(entry.url)
                out.append(entry)
        return out

    try:
        return asyncio.run(_run())
    except Exception as exc:  # pragma: no cover
        log.warning("crawl4ai run failed: %s", exc)
        return []


# --------------------------------------------------------------------------- #
# Brain mutation (atomic, de-duplicated)
# --------------------------------------------------------------------------- #
def append_entries(entries: Iterable[Entry], brain_path: str, min_relevance: float, dry_run: bool) -> int:
    if not os.path.exists(brain_path):
        log.error("brain not found at %s", brain_path)
        return 0
    with open(brain_path, "r", encoding="utf-8") as fh:
        text = fh.read()
    seen = existing_hashes(text)
    today = dt.date.today().isoformat()
    kept = []
    for e in entries:
        if e.hash in seen:
            continue
        if e.relevance < min_relevance:
            continue
        seen.add(e.hash)
        kept.append(e)
    if not kept:
        log.info("no new entries to append.")
        return 0
    block = f"\n<!-- crawl {today}: +{len(kept)} entries -->\n" + "".join(e.to_markdown() for e in kept)
    if dry_run:
        log.info("[dry-run] would append %d entries:\n%s", len(kept), block)
        return len(kept)
    # Atomic append: write temp in same dir then os.replace onto a temp target
    # and concatenate. To preserve history we append to the existing file via a
    # temp copy + replace.
    tmp_fd, tmp_path = tempfile.mkstemp(prefix=".lcm_brain_", suffix=".tmp", dir=os.path.dirname(brain_path))
    try:
        with os.fdopen(tmp_fd, "w", encoding="utf-8") as fh:
            fh.write(text)
            fh.write(block)
        os.replace(tmp_path, brain_path)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    log.info("appended %d new entries to %s", len(kept), brain_path)
    return len(kept)


# --------------------------------------------------------------------------- #
# File lock (advisory)
# --------------------------------------------------------------------------- #
def acquire_lock(lockfile: str) -> int | None:
    """Return an fd holding an exclusive lock, or None if another run holds it."""
    try:
        fd = os.open(lockfile, os.O_CREAT | os.O_EXCL | os.O_RDWR)
        os.write(fd, str(os.getpid()).encode("utf-8"))
        return fd
    except FileExistsError:
        log.warning("lockfile %s exists; another run may be in progress.", lockfile)
        return None


def release_lock(fd: int, lockfile: str) -> None:
    try:
        os.close(fd)
    except OSError:
        pass
    try:
        os.unlink(lockfile)
    except OSError:
        pass


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def setup_logging(verbose: bool, log_file: str | None) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    handlers = [logging.StreamHandler(sys.stderr)]
    if log_file:
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(name)s: %(message)s", handlers=handlers)


def parse_args(argv: list | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Grow SECOND-KNOWLEDGE-BRAIN.md for legacy-code-migration.")
    p.add_argument("--dry-run", action="store_true", help="score and print; do not write the brain")
    p.add_argument("--max-entries", type=int, default=50, help="max entries to keep after de-dup (default 50)")
    p.add_argument("--since-days", type=int, default=365, help="only ArXiv items published within N days (default 365)")
    p.add_argument("--min-relevance", type=float, default=0.05, help="drop entries below this relevance (default 0.05)")
    p.add_argument("--no-crawl4ai", action="store_true", help="disable optional HTML domain sources")
    p.add_argument("--timeout", type=float, default=20.0, help="per-request timeout in seconds (default 20)")
    p.add_argument("--brain", default=BRAIN, help="path to SECOND-KNOWLEDGE-BRAIN.md")
    p.add_argument("--list-keywords", action="store_true", help="print the relevance keyword set and exit")
    p.add_argument("-v", "--verbose", action="store_true", help="debug logging")
    return p.parse_args(argv)


def main(argv: list | None = None) -> int:
    args = parse_args(argv)
    setup_logging(args.verbose, LOG_FILE)
    if args.list_keywords:
        print("\n".join(RELEVANCE_KEYWORDS))
        return 0
    since = dt.date.today() - dt.timedelta(days=args.since_days)
    log.info("knowledge_updater starting (since=%s, min_relevance=%.3f, crawl4ai=%s)",
             since, args.min_relevance, not args.no_crawl4ai)

    lock = acquire_lock(LOCKFILE)
    if lock is None:
        log.warning("skipping run; lock held.")
        return 0
    try:
        entries = fetch_arxiv(since, max_per_category=args.max_entries, timeout=args.timeout)
        entries += fetch_domain_html(timeout=args.timeout, enabled=not args.no_crawl4ai)
        entries.sort(key=lambda e: e.relevance, reverse=True)
        entries = entries[: args.max_entries]
        added = append_entries(entries, args.brain, min_relevance=args.min_relevance, dry_run=args.dry_run)
        log.info("done; %d entries added.", added)
        return 0
    finally:
        release_lock(lock, LOCKFILE)


if __name__ == "__main__":
    sys.exit(main())
