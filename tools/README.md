# tools/ - knowledge pipeline for `legacy-code-migration`

`knowledge_updater.py` grows `SECOND-KNOWLEDGE-BRAIN.md` with scored,
de-duplicated, date-stamped entries. It is designed for a weekly cron and
degrades gracefully when the network or optional dependencies are unavailable.

## What it does
1. Queries the **ArXiv Atom API** (`export.arxiv.org/api/query`) for `cs.SE` and
   `cs.PL`, biased toward migration / legacy / transpilation keywords.
2. Optionally fetches authoritative HTML domain sources via **crawl4ai**
   (disabled / skipped if crawl4ai is not installed).
3. Parses each result into a normalized record (title, authors, date, url,
   abstract, source tier).
4. Relevance-scores against the domain keyword set (`--list-keywords`).
5. De-duplicates against hashes embedded as `<!--hash:<16hex>-->` comments in the
   knowledge brain.
6. Appends new entries **atomically** (temp file + `os.replace`) under an
   advisory lockfile so concurrent runs cannot corrupt the brain.

## Usage
```bash
python tools/knowledge_updater.py                  # crawl + append
python tools/knowledge_updater.py --dry-run        # score, print, do not write
python tools/knowledge_updater.py --max-entries 20
python tools/knowledge_updater.py --since-days 730
python tools/knowledge_updater.py --no-crawl4ai   # ArXiv only
python tools/knowledge_updater.py --list-keywords # print keyword set & exit
```

## Environment overrides
- `LCM_BRAIN_PATH` - alternate path to the knowledge brain.
- `LCM_LOCKFILE` - alternate lockfile path.
- `LCM_LOG_FILE` - alternate log file (default `tools/knowledge_updater.log`).

## Weekly cron example (Linux)
```cron
0 3 * * 1  cd /path/to/legacy-code-migration && python tools/knowledge_updater.py --since-days 14 >> tools/knowledge_updater.log 2>&1
```

## Graceful degradation
On any network or parse error the tool logs the failure and exits `0`; the
existing knowledge brain remains valid and the skill keeps operating from it.
No run ever deletes or truncates existing brain content.

## Exit codes
- `0` - success (including degraded / no-network runs and held-lock skips).
- `1` - usage error (argparse).
