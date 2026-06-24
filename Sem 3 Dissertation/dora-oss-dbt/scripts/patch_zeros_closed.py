#!/usr/bin/env python3
"""
Re-fetch bug issues for all repos currently at 0 using the `closed:` qualifier.

Rationale: the original ingest used `created:2022-01-01..2024-12-31`, which only
captures bugs OPENED and CLOSED within the window.  For repos with a pre-existing
backlog (bugs filed before 2022 that were resolved during 2022-2024), this returns
zero even though the team was actively fixing bugs.  The `closed:` qualifier instead
selects all issues CLOSED in the window, regardless of when they were opened.

Only repos that gain at least one issue are written to the DB — zero-gain repos are
left unchanged (they are genuinely external-tracker or have no closed bugs).

Usage:
    .venv/bin/python scripts/patch_zeros_closed.py
"""
import asyncio
import os
import signal
import subprocess
import sys
from pathlib import Path

import aiohttp
import duckdb
import pandas as pd
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")
sys.path.insert(0, str(Path(__file__).parent))
import ingest

TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set")

DB_PATH  = Path(__file__).parent.parent / "data" / "warehouse.duckdb"
CSV_PATH = Path(__file__).parent.parent / "data" / "bug_issues_zeros_closed.csv"
SESSION_TIMEOUT = aiohttp.ClientTimeout(total=120, connect=10, sock_read=90)

# Known external-tracker repos — GitHub Issues are absent or disabled; skip entirely.
SKIP_SLUGS = {
    "apache/camel",
    "apache/commons-lang",
    "apache/flink",
    "apache/hbase",
    "apache/shiro",
    "eclipse-ee4j/jersey",
    "hibernate/hibernate-orm",
    "django/django",           # uses Trac at bugs.djangoproject.com
}


def get_zero_slugs() -> list:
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
    return [r[0] for r in rows if r[0] not in SKIP_SLUGS]


async def fetch_bug_issues_closed(
    session: aiohttp.ClientSession,
    search_sem: asyncio.Semaphore,
    owner: str,
    repo: str,
) -> list:
    """Like ingest.fetch_bug_issues but bounded by closed: instead of created:."""
    slug   = f"{owner}/{repo}"
    labels = ingest.REPO_BUG_LABELS.get(slug, ["bug"])
    seen: set = set()
    rows: list = []
    for label in labels:
        if not label:
            continue
        base_query = f'repo:{owner}/{repo} type:issue state:closed label:"{label}"'
        items = await ingest.search_window(
            session, search_sem, base_query, "closed",
            ingest.WINDOW_START_D, ingest.WINDOW_END_D,
        )
        for issue in items:
            if "pull_request" in issue:
                continue
            num = issue["number"]
            if num in seen:
                continue
            closed = issue.get("closed_at")
            if not closed:
                continue
            seen.add(num)
            rows.append({
                "repo_slug":  slug,
                "number":     num,
                "created_at": issue.get("created_at", ""),
                "closed_at":  closed,
            })
    return rows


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
                        print(f"  Killed lock-holding PID {pid}", flush=True)
                    except ProcessLookupError:
                        pass
    except Exception:
        pass


def write_to_db(df: "pd.DataFrame", gained_slugs: list) -> None:
    kill_db_lock_holders()
    import time; time.sleep(1)
    conn = duckdb.connect(str(DB_PATH))
    for slug in gained_slugs:
        conn.execute("DELETE FROM raw.bug_issues WHERE repo_slug = ?", [slug])
    conn.execute("INSERT INTO raw.bug_issues SELECT * FROM df")
    total = conn.execute("SELECT COUNT(*) FROM raw.bug_issues").fetchone()[0]
    repos = conn.execute("SELECT COUNT(DISTINCT repo_slug) FROM raw.bug_issues").fetchone()[0]
    conn.close()
    print(f"  raw.bug_issues: {total:,} rows total across {repos} repos")


async def _main() -> None:
    if CSV_PATH.exists():
        print(f"Found {CSV_PATH.name} — skipping fetch, writing to DB …")
        df = pd.read_csv(CSV_PATH)
        gained = list(df["repo_slug"].unique())
        print(f"  {len(df):,} rows, {len(gained)} repos")
        write_to_db(df, gained)
        CSV_PATH.unlink()
        print("Done.")
        return

    zero_slugs = get_zero_slugs()
    print(f"Zero-issue repos to probe (excl. known external-tracker): {len(zero_slugs)}")

    search_sem = asyncio.Semaphore(1)
    sem        = asyncio.Semaphore(ingest.CONCURRENCY)
    rl         = ingest.RateLimiter()

    all_rows: list = []
    gained:   list = []

    connector = aiohttp.TCPConnector(limit=ingest.CONCURRENCY + 4, ttl_dns_cache=300)
    async with aiohttp.ClientSession(
        headers=ingest.HEADERS, connector=connector, timeout=SESSION_TIMEOUT
    ) as session:
        for i, slug in enumerate(zero_slugs, 1):
            owner, repo = slug.split("/", 1)
            print(f"[{i:03d}/{len(zero_slugs)}] {slug} …", flush=True)
            try:
                rows = await fetch_bug_issues_closed(session, search_sem, owner, repo)
            except Exception as exc:
                print(f"  ERROR: {exc}", flush=True)
                continue
            if rows:
                all_rows.extend(rows)
                gained.append(slug)
                print(f"  issues={len(rows)} ✓", flush=True)
            else:
                print(f"  issues=0", flush=True)

    print(f"\nRepos that gained issues with closed:: {len(gained)}/{len(zero_slugs)}")
    if gained:
        for s in gained:
            print(f"  {s}")
    print(f"Total new rows: {len(all_rows):,}")

    if not all_rows:
        print("Nothing to write.")
        return

    df = pd.DataFrame(all_rows)
    df.to_csv(CSV_PATH, index=False)
    print(f"Saved to {CSV_PATH.name} (safety net)")

    print(f"Writing to {DB_PATH} …")
    write_to_db(df, gained)
    CSV_PATH.unlink()
    print("Done.")


if __name__ == "__main__":
    asyncio.run(_main())
