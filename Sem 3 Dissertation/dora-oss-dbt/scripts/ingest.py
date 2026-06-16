#!/usr/bin/env python3
"""
Async ingest for N=300 repos → DuckDB raw schema.

Key improvements over v1:
  - asyncio + aiohttp: CONCURRENCY repos fetched in parallel
  - REST /pulls endpoint (5 000 req/hr) instead of Search API (30 req/min)
  - Early-stop pagination: stop when created_at < 2021-01-01 (PRs) or
    published_at exhausts the window (releases)
  - Checkpoint file (data/ingest_done.txt): safe to Ctrl-C and resume

Usage (from project root):
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python scripts/ingest.py

Output: data/warehouse.duckdb
    raw.pull_requests  — merged PRs 2022-2024
    raw.releases       — published non-prerelease releases 2022-2024
    raw.bug_issues     — closed bug-labelled issues 2022-2024
"""
import asyncio
import os
import sys
import time
from pathlib import Path

import aiohttp
import duckdb
import pandas as pd
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")
sys.path.insert(0, str(Path(__file__).parent))
from repos_full import FULL_REPOS as REPOS

TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set — copy .env.example to .env and add your token.")

BASE_URL      = "https://api.github.com"
WINDOW_START  = "2022-01-01T00:00:00Z"
WINDOW_END    = "2024-12-31T23:59:59Z"
PR_CUTOFF     = "2021-01-01T00:00:00Z"  # stop fetching PRs created before this
MAX_PAGES     = 20                        # hard cap per endpoint per repo (2 000 items)
CONCURRENCY   = 8                         # concurrent in-flight HTTP requests
DB_PATH       = Path(__file__).parent.parent / "data" / "warehouse.duckdb"
CHECKPOINT    = Path(__file__).parent.parent / "data" / "ingest_done.txt"

HEADERS = {
    "Authorization":        f"token {TOKEN}",
    "Accept":               "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

# Curated per-repo bug labels (discovered via discover_labels.py).
# Repos not listed here fall back to ["bug"].
REPO_BUG_LABELS: dict[str, list[str]] = {
    "microsoft/vscode":          ["bug", "regression", "recent-regression", "freeze-slow-crash-leak"],
    "angular/angular":           ["bug", "regression", "type: bug/fix"],
    "kubernetes/kubernetes":     ["kind/bug", "kind/regression"],
    "tensorflow/tensorflow":     ["type:bug", "regression issue", "prtype:bugfix"],
    "astral-sh/ruff":            ["bug"],
    "etcd-io/etcd":              ["type/bug"],
    "denoland/deno":             ["bug", "regression"],
    "rust-lang/cargo":           ["C-bug", "regression-from-stable-to-beta",
                                  "regression-from-stable-to-nightly",
                                  "regression-from-stable-to-stable"],
    "tiangolo/fastapi":          ["bug"],
    "tokio-rs/tokio":            ["C-bug", "I-crash"],
    "grpc/grpc-go":              ["Type: Bug"],
    "vercel/next.js":            ["bug"],
    "pallets/flask":             ["bug"],
    "gin-gonic/gin":             ["type/bug"],
    "spring-projects/spring-boot": ["type: bug", "type: regression"],
    "actix/actix-web":           ["C-bug"],
    "django/django":             ["bug"],
    "psf/requests":              ["Bug"],
    "requests/requests":         ["Bug"],
    "celery/celery":             ["Issue Type: Bug Report", "Issue Type: Regression",
                                  "Worker Crashes"],
    "scrapy/scrapy":             ["bug"],
    "apache/kafka":              [],   # no bug label on GitHub; MTTR will be null
    "hashicorp/terraform":       ["bug", "crash", "regression"],
    "neovim/neovim":             ["bug-crash", "bug-regression", "bug-vim"],
    "moby/moby":                 ["kind/bug", "kind/bugfix", "kind/regression"],
    "helm/helm":                 ["bug"],
}

# ---------------------------------------------------------------------------
# Rate limiter
# ---------------------------------------------------------------------------

class RateLimiter:
    """Sleep when GitHub rate-limit headroom drops below threshold."""
    async def check(self, headers: "aiohttp.CIMultiDictProxy"):
        remaining = int(headers.get("X-RateLimit-Remaining", 999))
        if remaining < 15:
            reset_at = int(headers.get("X-RateLimit-Reset", time.time() + 60))
            wait = max(1, reset_at - time.time()) + 2
            print(f"  [rate-limit] {remaining} req left — sleeping {wait:.0f}s", flush=True)
            await asyncio.sleep(wait)


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

async def _get(
    session: aiohttp.ClientSession,
    rl: RateLimiter,
    sem: asyncio.Semaphore,
    url: str,
    params: dict,
) -> list | None:
    """Single paginated GET. Returns parsed JSON list or None on terminal error."""
    async with sem:
        async with session.get(url, params=params) as resp:
            if resp.status in (404, 409, 451):
                return None
            if resp.status == 403:
                await rl.check(resp.headers)
                return None  # caller will retry or skip
            resp.raise_for_status()
            await rl.check(resp.headers)
            return await resp.json(content_type=None)


async def get_pages(
    session: aiohttp.ClientSession,
    rl: RateLimiter,
    sem: asyncio.Semaphore,
    url: str,
    params: dict | None = None,
) -> list:
    params = {**(params or {}), "per_page": 100}
    results = []
    for page in range(1, MAX_PAGES + 1):
        data = await _get(session, rl, sem, url, {**params, "page": page})
        if not data:
            break
        results.extend(data)
        if len(data) < 100:
            break
    return results


# ---------------------------------------------------------------------------
# Per-resource fetchers
# ---------------------------------------------------------------------------

async def fetch_prs(
    session: aiohttp.ClientSession,
    rl: RateLimiter,
    sem: asyncio.Semaphore,
    owner: str,
    repo: str,
) -> list:
    """
    Fetch merged PRs via REST /pulls (not Search API).

    Sorted by created_at DESC so we can stop early once we pass PR_CUTOFF
    (PRs created before 2021 are almost never merged in our 2022-2024 window).
    REST rate limit: 5 000 req/hr — no mandatory sleep between pages.
    """
    url = f"{BASE_URL}/repos/{owner}/{repo}/pulls"
    base = {"state": "closed", "sort": "created", "direction": "desc", "per_page": 100}
    rows = []
    for page in range(1, MAX_PAGES + 1):
        data = await _get(session, rl, sem, url, {**base, "page": page})
        if not data:
            break
        stop_early = False
        for pr in data:
            merged = pr.get("merged_at")
            created = pr.get("created_at", WINDOW_END)
            if not merged:
                if created < PR_CUTOFF:
                    stop_early = True
                continue
            if WINDOW_START <= merged <= WINDOW_END:
                rows.append({
                    "repo_slug":  f"{owner}/{repo}",
                    "number":     pr["number"],
                    "created_at": pr["created_at"],
                    "merged_at":  merged,
                    "labels":     [lbl["name"] for lbl in pr.get("labels", [])],
                })
            if created < PR_CUTOFF:
                stop_early = True
        if stop_early or len(data) < 100:
            break
    return rows


async def fetch_releases(
    session: aiohttp.ClientSession,
    rl: RateLimiter,
    sem: asyncio.Semaphore,
    owner: str,
    repo: str,
) -> list:
    raw = await get_pages(session, rl, sem, f"{BASE_URL}/repos/{owner}/{repo}/releases")
    rows = []
    for r in raw:
        pub = r.get("published_at")
        if not pub or pub < WINDOW_START or pub > WINDOW_END:
            continue
        if r.get("prerelease") or r.get("draft"):
            continue
        rows.append({
            "repo_slug":    f"{owner}/{repo}",
            "tag_name":     r["tag_name"],
            "published_at": pub,
        })
    return rows


async def fetch_bug_issues(
    session: aiohttp.ClientSession,
    rl: RateLimiter,
    sem: asyncio.Semaphore,
    owner: str,
    repo: str,
) -> list:
    slug   = f"{owner}/{repo}"
    labels = REPO_BUG_LABELS.get(slug, ["bug"])
    seen: set[int] = set()
    rows: list = []
    for label in labels:
        raw = await get_pages(
            session, rl, sem,
            f"{BASE_URL}/repos/{owner}/{repo}/issues",
            {"state": "closed", "labels": label, "since": WINDOW_START},
        )
        for issue in raw:
            if "pull_request" in issue:
                continue
            num = issue["number"]
            if num in seen:
                continue
            created = issue.get("created_at", "")
            closed  = issue.get("closed_at")
            if not closed or created < WINDOW_START or created > WINDOW_END:
                continue
            seen.add(num)
            rows.append({
                "repo_slug":  slug,
                "number":     num,
                "created_at": created,
                "closed_at":  closed,
            })
    return rows


# ---------------------------------------------------------------------------
# Shared result buffers (safe: asyncio is single-threaded)
# ---------------------------------------------------------------------------
_all_prs:      list = []
_all_releases: list = []
_all_issues:   list = []
_counter = 0


async def process_repo(
    session: aiohttp.ClientSession,
    rl: RateLimiter,
    sem: asyncio.Semaphore,
    slug: str,
    idx: int,
    total: int,
    done_set: set[str],
) -> None:
    global _counter
    if slug in done_set:
        _counter += 1
        return

    owner, repo = slug.split("/", 1)
    try:
        prs    = await fetch_prs(session, rl, sem, owner, repo)
        rels   = await fetch_releases(session, rl, sem, owner, repo)
        issues = await fetch_bug_issues(session, rl, sem, owner, repo)
    except Exception as exc:
        print(f"[{idx:03d}/{total}] {slug}  ERROR: {exc}", flush=True)
        return

    _all_prs.extend(prs)
    _all_releases.extend(rels)
    _all_issues.extend(issues)
    _counter += 1
    print(
        f"[{_counter:03d}/{total}] {slug}  "
        f"PRs={len(prs)}  Rels={len(rels)}  Issues={len(issues)}",
        flush=True,
    )

    with open(CHECKPOINT, "a") as f:
        f.write(slug + "\n")


# ---------------------------------------------------------------------------
# DuckDB writer
# ---------------------------------------------------------------------------

def load_to_duckdb() -> None:
    import json
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(str(DB_PATH))
    conn.execute("CREATE SCHEMA IF NOT EXISTS raw")

    for table, rows in [
        ("pull_requests", _all_prs),
        ("releases",      _all_releases),
        ("bug_issues",    _all_issues),
    ]:
        if not rows:
            print(f"  Warning: no rows for raw.{table}")
            continue
        df = pd.DataFrame(rows)
        conn.execute(f"CREATE OR REPLACE TABLE raw.{table} AS SELECT * FROM df")
        print(f"  raw.{table}: {len(df):,} rows")

    # repo_metadata: ecosystem labels, stars, language breakdown
    meta_path = DB_PATH.parent / "repo_metadata.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text())
        rows = []
        for r in meta:
            rows.append({
                "repo_slug":    r["slug"],
                "ecosystem":    r["ecosystem"],
                "stars":        r.get("stars"),
                "forks":        r.get("forks"),
                "primary_lang": r.get("primary_lang"),
                "lang_pct_json": json.dumps(r.get("lang_pct", {})),
            })
        df = pd.DataFrame(rows)
        conn.execute("CREATE OR REPLACE TABLE raw.repo_metadata AS SELECT * FROM df")
        print(f"  raw.repo_metadata: {len(df):,} rows")
    else:
        print("  Warning: data/repo_metadata.json not found — skipping")

    conn.close()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

async def _main() -> None:
    done_set: set[str] = set()
    if CHECKPOINT.exists():
        done_set = set(CHECKPOINT.read_text().splitlines())
        if done_set:
            print(f"Resuming: {len(done_set)}/{len(REPOS)} repos already done.")

    sem = asyncio.Semaphore(CONCURRENCY)
    rl  = RateLimiter()

    connector = aiohttp.TCPConnector(limit=CONCURRENCY + 4, ttl_dns_cache=300)
    async with aiohttp.ClientSession(headers=HEADERS, connector=connector) as session:
        tasks = [
            process_repo(session, rl, sem, slug, i, len(REPOS), done_set)
            for i, slug in enumerate(REPOS, 1)
        ]
        await asyncio.gather(*tasks)

    print(
        f"\nTotals: {len(_all_prs):,} PRs  "
        f"{len(_all_releases):,} releases  "
        f"{len(_all_issues):,} bug issues"
    )
    print(f"Writing to {DB_PATH} …")
    load_to_duckdb()
    print("Done.")


def main() -> None:
    asyncio.run(_main())


if __name__ == "__main__":
    main()
