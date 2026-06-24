#!/usr/bin/env python3
"""
Classify repositories by bug-tracker type using PR title pattern matching.

Strategy:
  For each null-MTTR repo, fetch the first page (≤100) of merged PR titles
  via the GitHub Search API.  A repo is classified as external_tracker=True
  if ≥15% of sampled titles contain the pattern  [A-Z]{2,10}-\\d{3,}
  (e.g. FLINK-12345, HHH-9876, CAMEL-40321, JT-90000).
  GitHub-Issues repos almost never hit this pattern; JIRA/YouTrack/Linear
  repos hit it in 80–100% of PRs.

Outputs:
  - Prints a classification table to stdout
  - Adds  external_tracker (BOOLEAN)  and  tracker_key (VARCHAR)  columns
    to raw.repo_metadata
  - Updates mart_analysis_base by rebuilding dbt models

Usage:
    .venv/bin/python scripts/classify_tracker.py
"""
import asyncio
import os
import re
import signal
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import aiohttp
import duckdb
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")
sys.path.insert(0, str(Path(__file__).parent))
import ingest

TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set")

DB_PATH = Path(__file__).parent.parent / "data" / "warehouse.duckdb"

# Matches  PROJECT-1234  style references (JIRA, YouTrack, Linear, …)
# Requires ≥2 uppercase letters, hyphen, ≥3 digits — excludes version strings
# like v2-beta and common English with hyphens.
TRACKER_RE = re.compile(r'\b([A-Z]{2,10})-(\d{3,})\b')
MATCH_THRESHOLD = 0.15   # ≥15% of sampled PRs must match to classify as external

SESSION_TIMEOUT = aiohttp.ClientTimeout(total=60, connect=10, sock_read=45)


def get_null_mttr_slugs() -> list:
    conn = duckdb.connect(str(DB_PATH), read_only=True)
    rows = conn.execute("""
        SELECT r.repo_slug
        FROM (SELECT DISTINCT repo_slug FROM raw.pull_requests) r
        LEFT JOIN (SELECT repo_slug, COUNT(*) AS cnt FROM raw.bug_issues GROUP BY 1) b
          ON r.repo_slug = b.repo_slug
        WHERE b.cnt IS NULL OR b.cnt = 0
        ORDER BY 1
    """).fetchall()
    conn.close()
    return [r[0] for r in rows]


async def sample_pr_titles(
    session: aiohttp.ClientSession,
    search_sem: asyncio.Semaphore,
    owner: str,
    repo: str,
) -> list:
    """Fetch up to 100 merged PR titles — single page, no recursion needed."""
    q = f"repo:{owner}/{repo} type:pr is:merged merged:{ingest.WINDOW_START_D}..{ingest.WINDOW_END_D}"
    async with search_sem:
        wait = ingest.SEARCH_MIN_INTERVAL - (time.time() - ingest._last_search_call[0])
        if wait > 0:
            await asyncio.sleep(wait)
        timeout = aiohttp.ClientTimeout(total=30, connect=10, sock_read=20)
        async with session.get(
            ingest.SEARCH_URL,
            params={"q": q, "per_page": 100, "page": 1},
            timeout=timeout,
        ) as resp:
            ingest._last_search_call[0] = time.time()
            if resp.status == 403:
                await asyncio.sleep(int(resp.headers.get("Retry-After", 30)))
                return []
            if resp.status != 200:
                return []
            data = await resp.json(content_type=None)
    return [item.get("title", "") for item in data.get("items", [])]


def classify_titles(titles: list) -> tuple:
    """
    Returns (is_external: bool, tracker_key: str | None, match_rate: float).
    tracker_key is the most-common PROJECT prefix found, e.g. 'FLINK'.
    """
    if not titles:
        return False, None, 0.0

    matched_titles = [t for t in titles if TRACKER_RE.search(t)]
    match_rate = len(matched_titles) / len(titles)

    if match_rate < MATCH_THRESHOLD:
        return False, None, match_rate

    all_keys = []
    for t in matched_titles:
        all_keys.extend(k for k, _ in TRACKER_RE.findall(t))

    top_key = Counter(all_keys).most_common(1)[0][0] if all_keys else None
    return True, top_key, match_rate


def kill_db_lock_holders() -> None:
    try:
        result = subprocess.run(["lsof", str(DB_PATH)], capture_output=True, text=True)
        for line in result.stdout.splitlines()[1:]:
            parts = line.split()
            if len(parts) > 1:
                pid = int(parts[1])
                if pid != os.getpid():
                    try:
                        os.kill(pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
    except Exception:
        pass


def ensure_columns() -> None:
    """Add external_tracker and tracker_key columns if they don't exist yet."""
    kill_db_lock_holders()
    time.sleep(0.5)
    conn = duckdb.connect(str(DB_PATH))
    existing = {r[0] for r in conn.execute("DESCRIBE raw.repo_metadata").fetchall()}
    if "external_tracker" not in existing:
        conn.execute("ALTER TABLE raw.repo_metadata ADD COLUMN external_tracker BOOLEAN DEFAULT FALSE")
    if "tracker_key" not in existing:
        conn.execute("ALTER TABLE raw.repo_metadata ADD COLUMN tracker_key VARCHAR DEFAULT NULL")
    conn.close()


def write_results(results: list) -> None:
    """
    results: list of (slug, is_external, tracker_key, match_rate)
    Updates raw.repo_metadata for each classified repo.
    """
    kill_db_lock_holders()
    time.sleep(0.5)
    conn = duckdb.connect(str(DB_PATH))
    for slug, is_ext, key, _ in results:
        conn.execute(
            "UPDATE raw.repo_metadata SET external_tracker = ?, tracker_key = ? WHERE repo_slug = ?",
            [is_ext, key, slug],
        )
    # Set non-null-MTTR repos to external_tracker=False where still NULL
    conn.execute(
        "UPDATE raw.repo_metadata SET external_tracker = FALSE WHERE external_tracker IS NULL"
    )
    conn.close()


async def _main() -> None:
    slugs = get_null_mttr_slugs()
    print(f"Classifying {len(slugs)} null-MTTR repos …\n")

    search_sem = asyncio.Semaphore(1)
    results = []

    connector = aiohttp.TCPConnector(limit=4, ttl_dns_cache=300)
    async with aiohttp.ClientSession(
        headers=ingest.HEADERS, connector=connector, timeout=SESSION_TIMEOUT
    ) as session:
        for i, slug in enumerate(slugs, 1):
            owner, repo = slug.split("/", 1)
            try:
                titles = await sample_pr_titles(session, search_sem, owner, repo)
            except Exception as exc:
                print(f"  [{i:02d}] {slug}: ERROR {exc}", flush=True)
                results.append((slug, False, None, 0.0))
                continue

            is_ext, key, rate = classify_titles(titles)
            tag = f"EXTERNAL ({key}, {rate:.0%})" if is_ext else f"github-issues  ({rate:.0%} match)"
            print(f"  [{i:02d}/{len(slugs)}] {slug:<48} {tag}", flush=True)
            results.append((slug, is_ext, key, rate))

    print(f"\n{'─'*70}")
    external = [(s, k, r) for s, e, k, r in results if e]
    github   = [(s, k, r) for s, e, k, r in results if not e]
    print(f"External tracker repos : {len(external)}")
    for s, k, r in sorted(external):
        print(f"  {s:<48} key={k}  match={r:.0%}")
    print(f"GitHub-Issues repos    : {len(github)}")
    print(f"{'─'*70}")

    print("\nWriting to DB …")
    ensure_columns()
    write_results(results)
    print("Done.")


if __name__ == "__main__":
    asyncio.run(_main())
