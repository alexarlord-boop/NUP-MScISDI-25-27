#!/usr/bin/env python3
"""
Swap 10 tutorial/low-signal repos with substantive active OSS projects.

Replaces all raw table rows and metadata for old slugs, then fetches
PRs + releases + bug-issues (using closed: qualifier for MTTR coverage)
for the 10 new repos.

Old → New:
  goldbergyoni/javascript-testing-best-practices → fastify/fastify       (JS)
  goldbergyoni/nodejs-testing-best-practices      → sequelize/sequelize   (JS)
  automerge/automerge-classic                     → cheeriojs/cheerio     (JS)
  vercel/next-learn                               → calcom/cal.com        (TS)
  satwikkansal/wtfpython                          → celery/celery         (Python)
  openai/shap-e                                   → dagster-io/dagster    (Python)
  ymcui/Chinese-LLaMA-Alpaca                      → langchain-ai/langchain(Python)
  itwanger/toBeBetterJavaer                       → google/error-prone    (Java)
  pxb1988/dex2jar                                 → plantuml/plantuml     (Java)
  dtolnay/miniserde                               → tokio-rs/axum         (Rust)

Usage:
    .venv/bin/python scripts/patch_swap_10.py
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
CSV_PATH = Path(__file__).parent.parent / "data" / "swap10_rows.csv"
SESSION_TIMEOUT = aiohttp.ClientTimeout(total=120, connect=10, sock_read=90)

REPLACEMENTS = [
    ("fastify/fastify",          "goldbergyoni/javascript-testing-best-practices", "JavaScript"),
    ("sequelize/sequelize",      "goldbergyoni/nodejs-testing-best-practices",      "JavaScript"),
    ("cheeriojs/cheerio",        "automerge/automerge-classic",                     "JavaScript"),
    ("calcom/cal.com",           "vercel/next-learn",                               "TypeScript"),
    ("celery/celery",            "satwikkansal/wtfpython",                          "Python"),
    ("dagster-io/dagster",       "openai/shap-e",                                   "Python"),
    ("langchain-ai/langchain",   "ymcui/Chinese-LLaMA-Alpaca",                      "Python"),
    ("google/error-prone",       "itwanger/toBeBetterJavaer",                       "Java"),
    ("plantuml/plantuml",        "pxb1988/dex2jar",                                 "Java"),
    ("tokio-rs/axum",            "dtolnay/miniserde",                               "Rust"),
]

NON_CODE = {
    "HTML", "CSS", "SCSS", "Less", "Markdown", "TeX", "PostScript",
    "Jupyter Notebook", "RMarkdown", "reStructuredText", "XML",
}

HEADERS_SYNC = {
    "Authorization":        f"token {TOKEN}",
    "Accept":               "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}


def fetch_repo_metadata(slug: str, ecosystem: str) -> dict:
    import requests as req_lib
    r = req_lib.get(
        f"https://api.github.com/repos/{slug}",
        headers=HEADERS_SYNC, timeout=15,
    ).json()
    langs_raw = req_lib.get(
        f"https://api.github.com/repos/{slug}/languages",
        headers=HEADERS_SYNC, timeout=15,
    ).json()
    code  = {k: v for k, v in langs_raw.items() if k not in NON_CODE}
    total = sum(langs_raw.values()) or 1
    lang_pct = {k: round(100 * v / total, 1)
                for k, v in sorted(langs_raw.items(), key=lambda x: -x[1])[:5]}
    primary = max(code, key=code.get) if code else None
    return {
        "repo_slug":     slug,
        "ecosystem":     ecosystem,
        "stars":         r.get("stargazers_count"),
        "forks":         r.get("forks_count"),
        "primary_lang":  primary,
        "lang_pct_json": json.dumps(lang_pct),
    }


async def fetch_bug_issues_closed(
    session: aiohttp.ClientSession,
    search_sem: asyncio.Semaphore,
    owner: str,
    repo: str,
) -> list:
    """Uses closed: qualifier to maximise MTTR coverage for incoming repos."""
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


async def _main() -> None:
    sem        = asyncio.Semaphore(ingest.CONCURRENCY)
    search_sem = asyncio.Semaphore(1)
    rl         = ingest.RateLimiter()

    prs_rows, rel_rows, iss_rows = [], [], []

    connector = aiohttp.TCPConnector(limit=ingest.CONCURRENCY + 4, ttl_dns_cache=300)
    async with aiohttp.ClientSession(
        headers=ingest.HEADERS, connector=connector, timeout=SESSION_TIMEOUT
    ) as session:
        for new_slug, old_slug, ecosystem in REPLACEMENTS:
            owner, repo = new_slug.split("/", 1)
            print(f"  Fetching {new_slug} …", flush=True)
            try:
                prs    = await ingest.fetch_prs(session, search_sem, owner, repo)
                rels   = await ingest.fetch_releases(session, rl, sem, owner, repo)
                issues = await fetch_bug_issues_closed(session, search_sem, owner, repo)
            except Exception as exc:
                print(f"    ERROR: {exc}", flush=True)
                continue
            prs_rows.extend(prs)
            rel_rows.extend(rels)
            iss_rows.extend(issues)
            print(f"    PRs={len(prs)}  Rels={len(rels)}  Issues={len(issues)}", flush=True)

    print("\nFetching metadata (sync) …")
    meta_rows = []
    for new_slug, _, ecosystem in REPLACEMENTS:
        print(f"  {new_slug}", flush=True)
        try:
            meta_rows.append(fetch_repo_metadata(new_slug, ecosystem))
            time.sleep(0.5)
        except Exception as exc:
            print(f"    ERROR: {exc}", flush=True)

    old_slugs = [old for _, old, _ in REPLACEMENTS]
    new_slugs = [new for new, _, _ in REPLACEMENTS]

    print(f"\nWriting to {DB_PATH} …")
    kill_db_lock_holders()
    time.sleep(1)
    conn = duckdb.connect(str(DB_PATH))

    for table, rows in [
        ("raw.pull_requests", prs_rows),
        ("raw.releases",      rel_rows),
        ("raw.bug_issues",    iss_rows),
    ]:
        for s in old_slugs + new_slugs:
            conn.execute(f"DELETE FROM {table} WHERE repo_slug = ?", [s])
        if rows:
            df = pd.DataFrame(rows)
            conn.execute(f"INSERT INTO {table} SELECT * FROM df")
            print(f"  {table}: +{len(df):,} rows", flush=True)

    for s in old_slugs + new_slugs:
        conn.execute("DELETE FROM raw.repo_metadata WHERE repo_slug = ?", [s])
    if meta_rows:
        meta_df = pd.DataFrame(meta_rows)
        conn.execute("INSERT INTO raw.repo_metadata SELECT * FROM meta_df")
        print(f"  raw.repo_metadata: +{len(meta_df)} rows", flush=True)

    total_repos = conn.execute(
        "SELECT COUNT(DISTINCT repo_slug) FROM raw.pull_requests"
    ).fetchone()[0]
    total_issues = conn.execute("SELECT COUNT(DISTINCT repo_slug) FROM raw.bug_issues").fetchone()[0]
    print(f"  repos in PR table: {total_repos}")
    print(f"  repos with bug issues: {total_issues}")
    conn.close()
    print("Done.")


if __name__ == "__main__":
    asyncio.run(_main())
