#!/usr/bin/env python3
"""
Follow-up fixes after patch_swap_10.py:
  1. trpc/trpc     — full fetch (calcom/cal.com errored; replaces vercel/next-learn slot)
  2. cheeriojs/cheerio  — re-fetch bug issues only (was 0; correct label now "Type: Bug")
  3. google/error-prone — re-fetch bug issues only (was 0; correct label now "type: bug")

Usage:
    .venv/bin/python scripts/patch_fixup.py
"""
import asyncio
import json
import os
import signal
import subprocess
import sys
import time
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

DB_PATH = Path(__file__).parent.parent / "data" / "warehouse.duckdb"
SESSION_TIMEOUT = aiohttp.ClientTimeout(total=120, connect=10, sock_read=90)

HEADERS_SYNC = {
    "Authorization":        f"token {TOKEN}",
    "Accept":               "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}
NON_CODE = {
    "HTML", "CSS", "SCSS", "Less", "Markdown", "TeX", "PostScript",
    "Jupyter Notebook", "RMarkdown", "reStructuredText", "XML",
}

# Full fetch needed (all tables)
FULL_FETCH = [("trpc/trpc", "TypeScript")]

# Bug-issues re-fetch only (PR/release data already correct)
ISSUES_ONLY = ["cheeriojs/cheerio", "google/error-prone"]


def fetch_repo_metadata(slug: str, ecosystem: str) -> dict:
    import requests as req_lib
    r = req_lib.get(f"https://api.github.com/repos/{slug}", headers=HEADERS_SYNC, timeout=15).json()
    langs_raw = req_lib.get(f"https://api.github.com/repos/{slug}/languages", headers=HEADERS_SYNC, timeout=15).json()
    code  = {k: v for k, v in langs_raw.items() if k not in NON_CODE}
    total = sum(langs_raw.values()) or 1
    lang_pct = {k: round(100 * v / total, 1) for k, v in sorted(langs_raw.items(), key=lambda x: -x[1])[:5]}
    primary = max(code, key=code.get) if code else None
    return {
        "repo_slug":     slug,
        "ecosystem":     ecosystem,
        "stars":         r.get("stargazers_count"),
        "forks":         r.get("forks_count"),
        "primary_lang":  primary,
        "lang_pct_json": json.dumps(lang_pct),
    }


async def fetch_issues_closed(session, search_sem, owner, repo):
    slug   = f"{owner}/{repo}"
    labels = ingest.REPO_BUG_LABELS.get(slug, ["bug"])
    seen: set = set()
    rows: list = []
    for label in labels:
        if not label:
            continue
        q = f'repo:{owner}/{repo} type:issue state:closed label:"{label}"'
        items = await ingest.search_window(session, search_sem, q, "closed", ingest.WINDOW_START_D, ingest.WINDOW_END_D)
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
            rows.append({"repo_slug": slug, "number": num,
                         "created_at": issue.get("created_at", ""), "closed_at": closed})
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
                        print(f"  Killed PID {pid}", flush=True)
                    except ProcessLookupError:
                        pass
    except Exception:
        pass


async def _main() -> None:
    sem        = asyncio.Semaphore(ingest.CONCURRENCY)
    search_sem = asyncio.Semaphore(1)
    rl         = ingest.RateLimiter()

    prs_rows, rel_rows, iss_rows = [], [], []
    full_slugs = []
    meta_rows  = []

    connector = aiohttp.TCPConnector(limit=ingest.CONCURRENCY + 4, ttl_dns_cache=300)
    async with aiohttp.ClientSession(
        headers=ingest.HEADERS, connector=connector, timeout=SESSION_TIMEOUT
    ) as session:

        for slug, ecosystem in FULL_FETCH:
            owner, repo = slug.split("/", 1)
            print(f"Full fetch: {slug} …", flush=True)
            try:
                prs    = await ingest.fetch_prs(session, search_sem, owner, repo)
                rels   = await ingest.fetch_releases(session, rl, sem, owner, repo)
                issues = await fetch_issues_closed(session, search_sem, owner, repo)
            except Exception as exc:
                print(f"  ERROR: {exc}", flush=True)
                continue
            prs_rows.extend(prs)
            rel_rows.extend(rels)
            iss_rows.extend(issues)
            full_slugs.append(slug)
            print(f"  PRs={len(prs)}  Rels={len(rels)}  Issues={len(issues)}", flush=True)

        for slug in ISSUES_ONLY:
            owner, repo = slug.split("/", 1)
            print(f"Issues re-fetch: {slug} …", flush=True)
            try:
                issues = await fetch_issues_closed(session, search_sem, owner, repo)
            except Exception as exc:
                print(f"  ERROR: {exc}", flush=True)
                continue
            iss_rows.extend(issues)
            print(f"  Issues={len(issues)}", flush=True)

    print("\nFetching metadata …")
    for slug, ecosystem in FULL_FETCH:
        print(f"  {slug}", flush=True)
        try:
            meta_rows.append(fetch_repo_metadata(slug, ecosystem))
            time.sleep(0.5)
        except Exception as exc:
            print(f"  ERROR: {exc}", flush=True)

    print(f"\nWriting to {DB_PATH} …")
    kill_db_lock_holders()
    time.sleep(1)
    conn = duckdb.connect(str(DB_PATH))

    # Full-fetch repos: clear + reinsert all tables
    for s in full_slugs + ["calcom/cal.com"]:   # also purge the failed calcom rows from metadata
        for table in ("raw.pull_requests", "raw.releases", "raw.bug_issues", "raw.repo_metadata"):
            conn.execute(f"DELETE FROM {table} WHERE repo_slug = ?", [s])

    if prs_rows:
        df = pd.DataFrame(prs_rows)
        conn.execute("INSERT INTO raw.pull_requests SELECT * FROM df")
        print(f"  raw.pull_requests: +{len(df):,}", flush=True)
    if rel_rows:
        df = pd.DataFrame(rel_rows)
        conn.execute("INSERT INTO raw.releases SELECT * FROM df")
        print(f"  raw.releases: +{len(df):,}", flush=True)
    if meta_rows:
        df = pd.DataFrame(meta_rows)
        conn.execute("INSERT INTO raw.repo_metadata SELECT * FROM df")
        print(f"  raw.repo_metadata: +{len(df)}", flush=True)

    # Issues-only repos: clear + reinsert bug_issues
    for s in ISSUES_ONLY + full_slugs:
        conn.execute("DELETE FROM raw.bug_issues WHERE repo_slug = ?", [s])
    if iss_rows:
        df = pd.DataFrame(iss_rows)
        conn.execute("INSERT INTO raw.bug_issues SELECT * FROM df")
        print(f"  raw.bug_issues: +{len(df):,}", flush=True)

    total_prs  = conn.execute("SELECT COUNT(DISTINCT repo_slug) FROM raw.pull_requests").fetchone()[0]
    total_iss  = conn.execute("SELECT COUNT(DISTINCT repo_slug) FROM raw.bug_issues").fetchone()[0]
    total_meta = conn.execute("SELECT COUNT(*) FROM raw.repo_metadata").fetchone()[0]
    print(f"  repos w/ PRs: {total_prs}  w/ issues: {total_iss}  metadata rows: {total_meta}")
    conn.close()
    print("Done.")


if __name__ == "__main__":
    asyncio.run(_main())
