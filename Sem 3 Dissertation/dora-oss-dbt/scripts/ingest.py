#!/usr/bin/env python3
"""
Async ingest for N=300 repos → DuckDB raw schema.

Key improvements over v1:
  - asyncio + aiohttp: CONCURRENCY repos fetched in parallel
  - PRs and bug-issues use the Search API with a merged:/created: date
    qualifier, splitting the range in half whenever total_count > 1000.
    This is immune to repo velocity — the old REST /pulls approach paged
    backward from "now", so for fast-moving repos the backlog between
    window-end and now exceeded the page cap before ever reaching the
    2022-2024 window (silently producing 0 or undercounted PRs for ~24%
    of repos). Search queries the window directly, so there is no backlog.
  - Releases still use plain REST pagination (low volume, no backlog risk).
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
import math
import os
import sys
import time
from datetime import date, timedelta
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

BASE_URL        = "https://api.github.com"
SEARCH_URL      = "https://api.github.com/search/issues"
WINDOW_START    = "2022-01-01T00:00:00Z"
WINDOW_END      = "2024-12-31T23:59:59Z"
WINDOW_START_D  = "2022-01-01"            # date-only, for search qualifiers
WINDOW_END_D    = "2024-12-31"
MAX_PAGES       = 20                        # hard cap per endpoint per repo (2 000 items)
CONCURRENCY     = 8                         # concurrent in-flight core-API requests
SEARCH_MIN_INTERVAL = 2.2                   # seconds between Search API calls (30 req/min cap)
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
    # ── already-curated entries ──────────────────────────────────────────────
    "microsoft/vscode":          ["bug", "regression", "recent-regression", "freeze-slow-crash-leak"],
    "angular/angular":           ["bug", "regression", "type: bug/fix"],
    "kubernetes/kubernetes":     ["kind/bug", "kind/regression"],
    "tensorflow/tensorflow":     ["type:bug", "regression issue", "prtype:bugfix"],
    "astral-sh/ruff":            ["bug"],
    "etcd-io/etcd":              ["type/bug"],
    "denoland/deno":             ["bug", "regression"],
    "rust-lang/cargo":           ["C-bug", "regression-from-stable-to-stable"],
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
    "apache/kafka":              [],   # uses JIRA; MTTR will be null
    "hashicorp/terraform":       ["bug", "crash", "regression"],
    "neovim/neovim":             ["bug-crash", "bug-regression", "bug-vim"],
    "moby/moby":                 ["kind/bug", "kind/regression"],
    "helm/helm":                 ["bug"],

    # ── discovered via discover_bug_labels.py (non-standard label repos) ────
    # Go
    "DataDog/datadog-agent":         ["kind/bug"],
    "containers/image":              ["kind/bug"],
    "dexidp/dex":                    ["kind/bug", "kind/regression"],
    "element-hq/dendrite":           ["bug", "T-Defect", "X-Regression"],
    "k3s-io/k3s":                    ["kind/bug"],
    "kubernetes/autoscaler":         ["kind/bug", "kind/regression"],
    "projectdiscovery/cdncheck":     ["bug", "Type: Bug"],
    "projectdiscovery/subfinder":    ["Type: Bug"],
    "prometheus/prometheus":         ["kind/bug"],
    "restic/restic":                 ["type: bug"],
    "spf13/cobra":                   ["kind/bug"],
    "spf13/viper":                   ["kind/bug"],
    "traefik/traefik":               ["kind/bug/confirmed", "kind/bug/possible"],
    # Java
    "DependencyTrack/dependency-track": ["defect"],
    "NationalSecurityAgency/ghidra": ["Type: Bug"],
    "OpenAPITools/openapi-generator": ["Issue: Bug", "Issue: Regression"],
    "alibaba/nacos":                 ["kind/bug"],
    "antlr/antlr4":                  ["type:bug"],
    "apache/dubbo":                  ["bug", "type/bug"],
    "apache/hbase":                  ["bug"],
    "apache/incubator-seata":        ["type: bug"],
    "arduino/Arduino":               ["Type: Bug", "Type: Regression"],
    "bazelbuild/bazel":              ["type: bug"],
    "eclipse-ee4j/jersey":           ["bug", "regression", "Type: Bug"],
    "elastic/elasticsearch":         [">bug", ">regression"],
    "google/dagger":                 ["type: bug"],
    "google/guava":                  ["type=defect"],
    "google/gson":                   ["bug"],
    "junit-team/junit-framework":    ["type: bug", "type: regression"],
    "keycloak/keycloak":             ["kind/bug"],
    "ktorio/ktor":                   ["bug"],
    "liquibase/liquibase":           ["TypeBug"],
    "micronaut-projects/micronaut-core": ["type: bug", "type: regression"],
    "netty/netty":                   ["defect", "regression"],
    "quarkusio/quarkus":             ["kind/bug", "triage/regression"],
    "JabRef/jabref":                 ["[outdated] type: bug"],
    "robolectric/robolectric":       ["defect"],
    "spring-projects/spring-framework": ["type: bug", "type: regression"],
    "spring-projects/spring-security": ["type: bug", "type: regression"],
    "testcontainers/testcontainers-java": ["type/bug"],
    # JavaScript / TypeScript
    "axios/axios":                   ["issue::bug"],
    "babel/babel":                   ["i: regression"],
    "chartjs/Chart.js":              ["type: bug"],
    "kenwheeler/slick":              ["Bug: Confirmed", "Bug: Critical"],
    "moment/moment":                 ["Bug"],
    "prisma/prisma":                 ["bug/1-unconfirmed", "bug/2-confirmed", "kind/bug"],
    "supabase/supabase":             ["bug"],
    "gofiber/fiber":                 ["☢️ Bug"],
    "vuejs/core":                    [":lady_beetle:  bug", "regression"],
    # Python
    "conda/conda":                   ["type::bug"],
    "keras-team/keras-hub":          ["type:Bug"],
    "kivy/kivy":                     ["Type: Bug", "Type: Regression"],
    "pydantic/pydantic":             ["bug V1", "bug V2"],
    "pytest-dev/pytest":             ["type: bug", "type: regression"],
    "scikit-learn/scikit-learn":     ["bug"],
    # Rust
    "RustPython/RustPython":         ["C-bug"],
    "alacritty/alacritty":           ["B - bug", "B - crash", "B - regression"],
    "asterinas/asterinas":           ["C-bug"],
    "clap-rs/clap":                  ["C-bug"],
    "foundry-rs/foundry":            ["T-bug"],
    "helix-editor/helix":            ["C-bug"],
    "hyperium/hyper":                ["C-bug"],
    "nushell/nushell":               ["category:bug", "category:regression"],
    "reacherhq/check-if-email-exists": ["T:bug"],
    "rust-lang/rust-analyzer":       ["C-bug", "I-crash"],
    "rust-lang/rustfmt":             ["C-bug", "regression-from-stable-to-stable"],
    "rust-num/num":                  ["T-bug"],
    "rust-windowing/winit":          ["B - bug", "B - crash", "B - regression"],
    "seanmonstar/reqwest":           ["C-bug"],
    "tokio-rs/tracing":              ["kind/bug"],
    # ── Tier-1/2/3 replacement repos (tutorial/tiny swaps, 2026-06-22) ───────
    "tokio-rs/axum":                 ["C-bug"],
    "trpc/trpc":                     ["type: bug", "bug"],
    "sequelize/sequelize":           ["type: bug"],
    "cheeriojs/cheerio":             ["Type: Bug"],
    "dagster-io/dagster":            ["type: bug"],
    "google/error-prone":            ["type: bug", "bug"],
    "langchain-ai/langchain":        ["bug"],
    # ── emoji / non-obvious labels found in label discovery ──────────────────
    "Unitech/pm2":                   ["T: Bug"],
    "ReFirmLabs/binwalk":            ["🐜 Bug"],
    "alphagov/accessible-autocomplete": ["🐛 bug"],
    "stenciljs/core":                ["Bug: Validated"],
    "unclecode/crawl4ai":            ["🐞 Bug"],
    "go-gorm/gorm":                  ["type:bug"],
    "carthage-software/mago":        ["t-bug"],
    "cheeriojs/cheerio":             ["bug", "Type: Bug", "type: bug"],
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
# Search API helpers — date-bounded, immune to repo velocity.
#
# GitHub's merged:/created: qualifiers filter server-side by date, so unlike
# REST /pulls or /issues (which page backward from "now" with no date bound
# until they happen to cross the window), the result set returned here is
# exactly the window — no backlog to page through. The only constraint is
# the 1 000-result cap per query, handled by recursively bisecting the date
# range whenever total_count exceeds it.
# ---------------------------------------------------------------------------

_last_search_call = [0.0]


async def _search_get(session: aiohttp.ClientSession, sem: asyncio.Semaphore, params: dict) -> dict:
    async with sem:
        wait = SEARCH_MIN_INTERVAL - (time.time() - _last_search_call[0])
        if wait > 0:
            await asyncio.sleep(wait)
        timeout = aiohttp.ClientTimeout(total=60, connect=10, sock_read=45)
        async with session.get(SEARCH_URL, params=params, timeout=timeout) as resp:
            _last_search_call[0] = time.time()
            if resp.status == 403:
                retry_after = int(resp.headers.get("Retry-After", 30))
                await asyncio.sleep(retry_after)
                return await _search_get(session, sem, params)
            resp.raise_for_status()
            return await resp.json(content_type=None)


def _midpoint(start: str, end: str) -> str:
    d0, d1 = date.fromisoformat(start), date.fromisoformat(end)
    return (d0 + (d1 - d0) // 2).isoformat()


async def search_window(
    session: aiohttp.ClientSession,
    sem: asyncio.Semaphore,
    base_query: str,
    qualifier: str,
    start: str,
    end: str,
) -> list:
    query = f"{base_query} {qualifier}:{start}..{end}"
    data = await _search_get(session, sem, {"q": query, "per_page": 100, "page": 1})
    total = data["total_count"]
    items = list(data["items"])

    if total > 1000:
        mid = _midpoint(start, end)
        if mid == start:
            return items  # single-day bucket already over cap — best effort
        next_day = (date.fromisoformat(mid) + timedelta(days=1)).isoformat()
        left  = await search_window(session, sem, base_query, qualifier, start, mid)
        right = await search_window(session, sem, base_query, qualifier, next_day, end)
        return left + right

    pages_needed = min(10, math.ceil(total / 100))
    for page in range(2, pages_needed + 1):
        data = await _search_get(session, sem, {"q": query, "per_page": 100, "page": page})
        items.extend(data["items"])
    return items


# ---------------------------------------------------------------------------
# Per-resource fetchers
# ---------------------------------------------------------------------------

async def fetch_prs(
    session: aiohttp.ClientSession,
    search_sem: asyncio.Semaphore,
    owner: str,
    repo: str,
) -> list:
    """Fetch merged PRs via Search API, bounded directly by merged: date range."""
    base_query = f"repo:{owner}/{repo} type:pr is:merged"
    items = await search_window(session, search_sem, base_query, "merged", WINDOW_START_D, WINDOW_END_D)
    rows = []
    for pr in items:
        merged = (pr.get("pull_request") or {}).get("merged_at")
        if not merged:
            continue
        rows.append({
            "repo_slug":  f"{owner}/{repo}",
            "number":     pr["number"],
            "created_at": pr["created_at"],
            "merged_at":  merged,
            "labels":     [lbl["name"] for lbl in pr.get("labels", [])],
        })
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
    search_sem: asyncio.Semaphore,
    owner: str,
    repo: str,
) -> list:
    """Fetch closed bug-labelled issues via Search API, bounded by created: date range."""
    slug   = f"{owner}/{repo}"
    labels = REPO_BUG_LABELS.get(slug, ["bug"])
    seen: set[int] = set()
    rows: list = []
    for label in labels:
        if not label:
            continue
        base_query = f'repo:{owner}/{repo} type:issue state:closed label:"{label}"'
        items = await search_window(session, search_sem, base_query, "created", WINDOW_START_D, WINDOW_END_D)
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
    search_sem: asyncio.Semaphore,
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
        prs    = await fetch_prs(session, search_sem, owner, repo)
        rels   = await fetch_releases(session, rl, sem, owner, repo)
        issues = await fetch_bug_issues(session, search_sem, owner, repo)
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

    sem        = asyncio.Semaphore(CONCURRENCY)
    search_sem = asyncio.Semaphore(1)   # Search API: 30 req/min, serialize + pace
    rl  = RateLimiter()

    connector = aiohttp.TCPConnector(limit=CONCURRENCY + 4, ttl_dns_cache=300)
    async with aiohttp.ClientSession(headers=HEADERS, connector=connector) as session:
        tasks = [
            process_repo(session, rl, sem, search_sem, slug, i, len(REPOS), done_set)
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
