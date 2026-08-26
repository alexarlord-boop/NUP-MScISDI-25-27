#!/usr/bin/env python3
"""
Idempotent async ingest for N=300 repos → DuckDB raw schema.

Improvements over the original iterative approach:
  - CREATE TABLE IF NOT EXISTS + per-repo DELETE/INSERT (upsert) instead of
    CREATE OR REPLACE TABLE — safe to interrupt and re-run at any granularity.
  - Uses `closed:` qualifier for bug issues, capturing pre-window backlog closed
    during the study window (fixes the zero-MTTR problem without a separate patch).
  - Fetches created_at_repo and contributor_count in the same loop — no separate
    fetch_repo_features.py needed.
  - Checkpoint is the DB itself: repos with created_at_repo populated are skipped.
  - --repos SLUG [SLUG ...] for targeted re-ingestion of specific repos.
  - --window START END to override the default 2022-01-01..2024-12-31 (use this
    to extend to 2021-01-01..2025-06-30 for ITS implementation).
  - --force to re-fetch even repos already in the DB checkpoint.

Usage:
    mise run ingest
    mise run ingest-repo -- owner/repo
    mise run ingest-window -- 2021-01-01 2025-06-30
    .venv/bin/python scripts/ingest.py [--repos owner/repo ...] [--window START END] [--force]
"""
import argparse
import asyncio
import json
import math
import os
import re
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
from repos_full import FULL_REPOS

TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set — copy .env.example to .env and add your token.")

BASE_URL             = "https://api.github.com"
SEARCH_URL           = "https://api.github.com/search/issues"
DEFAULT_START        = "2022-01-01"
DEFAULT_END          = "2024-12-31"
MAX_PAGES            = 100
# get_pages() is used only for GitHub Releases (fetch_releases): that endpoint
# has no server-side date filter and returns newest-first, so a page cap
# silently truncates a repo's OLDEST releases first — invisible to the
# client-side window filter in fetch_releases, which never even sees the
# missing pages. 20 pages (2,000 releases) was hit by googleapis/google-cloud-
# python (2026-08-19, D-18): its full ingested history was Feb 2025-Jun 2026
# only, missing 2023-2024 entirely. 100 pages (10,000 releases) covers this
# repo's release rate (~120/mo) back through 2022. PR/issue fetching uses the
# date-bounded Search API instead and is unaffected by this constant.
CONCURRENCY          = 8
SEARCH_MIN_INTERVAL  = 2.2   # seconds between Search API calls (30 req/min cap)
DB_PATH              = Path(__file__).parent.parent / "data" / "warehouse.duckdb"

HEADERS = {
    "Authorization":        f"token {TOKEN}",
    "Accept":               "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

NON_CODE_LANGS = {
    "HTML", "CSS", "SCSS", "Less", "Markdown", "TeX", "PostScript",
    "Jupyter Notebook", "RMarkdown", "reStructuredText", "XML",
}

# Per-repo bug labels, curated from discover_bug_labels.py.
# Empty list = external tracker (JIRA/Trac/YouTrack); MTTR will be null.
# Repos not listed here fall back to ["bug"].
REPO_BUG_LABELS: dict[str, list[str]] = {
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
    "celery/celery":             ["Issue Type: Bug Report", "Issue Type: Regression", "Worker Crashes"],
    "scrapy/scrapy":             ["bug"],
    "apache/kafka":              [],   # JIRA
    "hashicorp/terraform":       ["bug", "crash", "regression"],
    "neovim/neovim":             ["bug-crash", "bug-regression", "bug-vim"],
    "moby/moby":                 ["kind/bug", "kind/regression"],
    "helm/helm":                 ["bug"],
    # Go
    "DataDog/datadog-agent":     ["kind/bug"],
    "containers/image":          ["kind/bug"],
    "dexidp/dex":                ["kind/bug", "kind/regression"],
    "element-hq/dendrite":       ["bug", "T-Defect", "X-Regression"],
    "k3s-io/k3s":                ["kind/bug"],
    "kubernetes/autoscaler":     ["kind/bug", "kind/regression"],
    "projectdiscovery/cdncheck": ["bug", "Type: Bug"],
    "projectdiscovery/subfinder":["Type: Bug"],
    "prometheus/prometheus":     ["kind/bug"],
    "restic/restic":             ["type: bug"],
    "spf13/cobra":               ["kind/bug"],
    "spf13/viper":               ["kind/bug"],
    "traefik/traefik":           ["kind/bug/confirmed", "kind/bug/possible"],
    # Java
    "DependencyTrack/dependency-track": ["defect"],
    "NationalSecurityAgency/ghidra": ["Type: Bug"],
    "OpenAPITools/openapi-generator": ["Issue: Bug", "Issue: Regression"],
    "alibaba/nacos":             ["kind/bug"],
    "antlr/antlr4":              ["type:bug"],
    "apache/camel":              [],   # JIRA
    "apache/commons-lang":       [],   # JIRA
    "apache/dubbo":              ["bug", "type/bug"],
    "apache/flink":              [],   # JIRA
    "apache/hbase":              [],   # JIRA
    "apache/shiro":              [],   # JIRA
    "apache/incubator-seata":    ["type: bug"],
    "arduino/Arduino":           ["Type: Bug", "Type: Regression"],
    "bazelbuild/bazel":          ["type: bug"],
    "eclipse-ee4j/jersey":       [],   # JIRA
    "elastic/elasticsearch":     [">bug", ">regression"],
    "google/dagger":             ["type: bug"],
    "google/guava":              ["type=defect"],
    "google/gson":               ["bug"],
    "hibernate/hibernate-orm":   [],   # JIRA
    "junit-team/junit-framework":["type: bug", "type: regression"],
    "keycloak/keycloak":         ["kind/bug"],
    "ktorio/ktor":               ["bug"],
    "liquibase/liquibase":       ["TypeBug"],
    "micronaut-projects/micronaut-core": ["type: bug", "type: regression"],
    "netty/netty":               ["defect", "regression"],
    "quarkusio/quarkus":         ["kind/bug", "triage/regression"],
    "JabRef/jabref":             ["[outdated] type: bug"],
    "robolectric/robolectric":   ["defect"],
    "spring-projects/spring-framework": ["type: bug", "type: regression"],
    "spring-projects/spring-security":  ["type: bug", "type: regression"],
    "testcontainers/testcontainers-java": ["type/bug"],
    "google/error-prone":        ["type: bug", "bug"],
    # JavaScript / TypeScript
    "axios/axios":               ["issue::bug"],
    "babel/babel":               ["i: regression"],
    "chartjs/Chart.js":          ["type: bug"],
    "kenwheeler/slick":          ["Bug: Confirmed", "Bug: Critical"],
    "moment/moment":             ["Bug"],
    "prisma/prisma":             ["bug/1-unconfirmed", "bug/2-confirmed", "kind/bug"],
    "supabase/supabase":         ["bug"],
    "gofiber/fiber":             ["☢️ Bug"],
    "vuejs/core":                [":lady_beetle:  bug", "regression"],
    "trpc/trpc":                 ["type: bug", "bug"],
    "sequelize/sequelize":       ["type: bug"],
    "cheeriojs/cheerio":         ["bug", "Type: Bug", "type: bug"],
    # Python
    "conda/conda":               ["type::bug"],
    "keras-team/keras-hub":      ["type:Bug"],
    "kivy/kivy":                 ["Type: Bug", "Type: Regression"],
    "pydantic/pydantic":         ["bug V1", "bug V2"],
    "pytest-dev/pytest":         ["type: bug", "type: regression"],
    "scikit-learn/scikit-learn": ["bug"],
    "dagster-io/dagster":        ["type: bug"],
    "langchain-ai/langchain":    ["bug"],
    # Rust
    "RustPython/RustPython":     ["C-bug"],
    "alacritty/alacritty":       ["B - bug", "B - crash", "B - regression"],
    "asterinas/asterinas":       ["C-bug"],
    "clap-rs/clap":              ["C-bug"],
    "foundry-rs/foundry":        ["T-bug"],
    "helix-editor/helix":        ["C-bug"],
    "hyperium/hyper":            ["C-bug"],
    "nushell/nushell":           ["category:bug", "category:regression"],
    "reacherhq/check-if-email-exists": ["T:bug"],
    "rust-lang/rust-analyzer":   ["C-bug", "I-crash"],
    "rust-lang/rustfmt":         ["C-bug", "regression-from-stable-to-stable"],
    "rust-num/num":              ["T-bug"],
    "rust-windowing/winit":      ["B - bug", "B - crash", "B - regression"],
    "seanmonstar/reqwest":       ["C-bug"],
    "tokio-rs/tracing":          ["kind/bug"],
    "tokio-rs/axum":             ["C-bug"],
    # Misc
    "Unitech/pm2":               ["T: Bug"],
    "ReFirmLabs/binwalk":        ["🐜 Bug"],
    "alphagov/accessible-autocomplete": ["🐛 bug"],
    "stenciljs/core":            ["Bug: Validated"],
    "unclecode/crawl4ai":        ["🐞 Bug"],
    "go-gorm/gorm":              ["type:bug"],
    "carthage-software/mago":    ["t-bug"],
}


# ─────────────────────────────────────────────────────────────────────────────
# Rate limiter
# ─────────────────────────────────────────────────────────────────────────────

class RateLimiter:
    async def check(self, headers: "aiohttp.CIMultiDictProxy") -> None:
        remaining = int(headers.get("X-RateLimit-Remaining", 999))
        if remaining < 15:
            reset_at = int(headers.get("X-RateLimit-Reset", time.time() + 60))
            wait = max(1, reset_at - time.time()) + 2
            print(f"  [rate-limit] {remaining} req left — sleeping {wait:.0f}s", flush=True)
            await asyncio.sleep(wait)


# ─────────────────────────────────────────────────────────────────────────────
# HTTP helpers
# ─────────────────────────────────────────────────────────────────────────────

async def _get(
    session: aiohttp.ClientSession,
    rl: RateLimiter,
    sem: asyncio.Semaphore,
    url: str,
    params: dict,
) -> list | dict | None:
    async with sem:
        _get_timeout = aiohttp.ClientTimeout(total=120, connect=10, sock_read=90)
        async with session.get(url, params=params, timeout=_get_timeout) as resp:
            if resp.status in (404, 409, 451):
                return None
            if resp.status == 403:
                await rl.check(resp.headers)
                return None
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


# ─────────────────────────────────────────────────────────────────────────────
# Search API — date-bounded, immune to repo velocity.
# Recursively bisects date range when total_count > 1000.
# ─────────────────────────────────────────────────────────────────────────────

_last_search_call = [0.0]


async def _search_get(
    session: aiohttp.ClientSession, sem: asyncio.Semaphore, params: dict
) -> dict:
    async with sem:
        wait = SEARCH_MIN_INTERVAL - (time.time() - _last_search_call[0])
        if wait > 0:
            await asyncio.sleep(wait)
        timeout = aiohttp.ClientTimeout(total=360, connect=10, sock_read=300)
        for attempt in range(3):
            try:
                async with session.get(SEARCH_URL, params=params, timeout=timeout) as resp:
                    _last_search_call[0] = time.time()
                    if resp.status == 403:
                        retry_after = int(resp.headers.get("Retry-After", 30))
                        await asyncio.sleep(retry_after)
                        continue
                    resp.raise_for_status()
                    return await resp.json(content_type=None)
            except asyncio.TimeoutError:
                backoff = 10 * (2 ** attempt)
                print(f"  [search-timeout] attempt {attempt+1}/3, retrying in {backoff}s", flush=True)
                await asyncio.sleep(backoff)
        raise asyncio.TimeoutError(f"Search API timed out after 3 attempts: {params.get('q','')[:80]}")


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
    data  = await _search_get(session, sem, {"q": query, "per_page": 100, "page": 1})
    total = data["total_count"]
    items = list(data["items"])

    if total > 1000:
        mid = _midpoint(start, end)
        if mid == start:
            return items
        next_day = (date.fromisoformat(mid) + timedelta(days=1)).isoformat()
        left  = await search_window(session, sem, base_query, qualifier, start, mid)
        right = await search_window(session, sem, base_query, qualifier, next_day, end)
        return left + right

    for page in range(2, min(10, math.ceil(total / 100)) + 1):
        data = await _search_get(session, sem, {"q": query, "per_page": 100, "page": page})
        items.extend(data["items"])
    return items


# ─────────────────────────────────────────────────────────────────────────────
# Per-resource fetchers
# ─────────────────────────────────────────────────────────────────────────────

async def fetch_prs(
    session: aiohttp.ClientSession,
    search_sem: asyncio.Semaphore,
    owner: str,
    repo: str,
    start: str,
    end: str,
) -> list[dict]:
    base_query = f"repo:{owner}/{repo} type:pr is:merged"
    items = await search_window(session, search_sem, base_query, "merged", start, end)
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
            "author":     (pr.get("user") or {}).get("login"),
        })
    return rows


async def fetch_releases(
    session: aiohttp.ClientSession,
    rl: RateLimiter,
    sem: asyncio.Semaphore,
    owner: str,
    repo: str,
    start: str,
    end: str,
) -> list[dict]:
    raw = await get_pages(session, rl, sem, f"{BASE_URL}/repos/{owner}/{repo}/releases")
    window_start_z = start + "T00:00:00Z"
    window_end_z   = end   + "T23:59:59Z"
    rows = []
    for r in raw:
        pub = r.get("published_at")
        if not pub or pub < window_start_z or pub > window_end_z:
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
    start: str,
    end: str,
) -> list[dict]:
    """Fetch closed bug issues using `closed:` qualifier.

    Using `closed:` rather than `created:` captures pre-window bugs resolved
    during the study window — essential for accurate MTTR estimates in repos
    with a pre-existing backlog.
    """
    slug   = f"{owner}/{repo}"
    labels = REPO_BUG_LABELS.get(slug, ["bug"])
    seen: set[int] = set()
    rows: list[dict] = []
    for label in labels:
        if not label:
            continue
        base_query = f'repo:{owner}/{repo} type:issue state:closed label:"{label}"'
        items = await search_window(session, search_sem, base_query, "closed", start, end)
        for issue in items:
            if "pull_request" in issue:
                continue
            num    = issue["number"]
            closed = issue.get("closed_at")
            if num in seen or not closed:
                continue
            seen.add(num)
            rows.append({
                "repo_slug":  slug,
                "number":     num,
                "created_at": issue.get("created_at", ""),
                "closed_at":  closed,
            })
    return rows


async def fetch_repo_meta(
    session: aiohttp.ClientSession,
    rl: RateLimiter,
    sem: asyncio.Semaphore,
    owner: str,
    repo: str,
    ecosystem: str,
) -> dict:
    """Fetch repo metadata, star/fork counts, language breakdown, and contributor count."""
    slug = f"{owner}/{repo}"

    # Basic repo info
    meta = await _get(session, rl, sem, f"{BASE_URL}/repos/{owner}/{repo}", {})
    if not meta or not isinstance(meta, dict):
        meta = {}

    # Language breakdown
    langs_raw: dict = {}
    langs_data = await _get(session, rl, sem, f"{BASE_URL}/repos/{owner}/{repo}/languages", {})
    if isinstance(langs_data, dict):
        langs_raw = langs_data

    code_langs = {k: v for k, v in langs_raw.items() if k not in NON_CODE_LANGS}
    total_bytes = sum(langs_raw.values()) or 1
    lang_pct = {
        k: round(100 * v / total_bytes, 1)
        for k, v in sorted(langs_raw.items(), key=lambda x: -x[1])[:5]
    }
    primary_lang = max(code_langs, key=code_langs.get) if code_langs else None

    # Contributor count via Link header (one request, no pagination needed)
    contributor_count = None
    async with sem:
        try:
            async with session.get(
                f"{BASE_URL}/repos/{owner}/{repo}/contributors",
                params={"per_page": 1, "anon": "true"},
                headers=HEADERS,
                timeout=aiohttp.ClientTimeout(total=30, connect=10, sock_read=20),
            ) as resp:
                await rl.check(resp.headers)
                if resp.status == 200:
                    link = resp.headers.get("Link", "")
                    m = re.search(r'page=(\d+)>;\s*rel="last"', link)
                    if m:
                        contributor_count = int(m.group(1))
                    else:
                        items = await resp.json(content_type=None)
                        contributor_count = len(items) if isinstance(items, list) else 1
        except Exception:
            pass

    return {
        "repo_slug":         slug,
        "ecosystem":         ecosystem,
        "stars":             meta.get("stargazers_count"),
        "forks":             meta.get("forks_count"),
        "primary_lang":      primary_lang,
        "lang_pct_json":     json.dumps(lang_pct),
        "created_at_repo":   (meta.get("created_at") or "")[:10] or None,
        "contributor_count": contributor_count,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Schema + idempotent writes
# ─────────────────────────────────────────────────────────────────────────────

def init_schema(conn: duckdb.DuckDBPyConnection) -> None:
    conn.execute("CREATE SCHEMA IF NOT EXISTS raw")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw.pull_requests (
            repo_slug  VARCHAR,
            number     INTEGER,
            created_at VARCHAR,
            merged_at  VARCHAR,
            labels     VARCHAR[],
            author     VARCHAR       -- PR author login (enables contributor churn, H2 analysis)
        )
    """)
    # Migration: add author column if table pre-dates this field
    existing_cols = {r[1] for r in conn.execute("PRAGMA table_info('raw.pull_requests')").fetchall()}
    if "author" not in existing_cols:
        conn.execute("ALTER TABLE raw.pull_requests ADD COLUMN author VARCHAR")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw.releases (
            repo_slug    VARCHAR,
            tag_name     VARCHAR,
            published_at VARCHAR
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw.bug_issues (
            repo_slug  VARCHAR,
            number     INTEGER,
            created_at VARCHAR,
            closed_at  VARCHAR
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw.repo_metadata (
            repo_slug         VARCHAR PRIMARY KEY,
            ecosystem         VARCHAR,
            stars             INTEGER,
            forks             INTEGER,
            primary_lang      VARCHAR,
            lang_pct_json     VARCHAR,
            created_at_repo   VARCHAR,
            contributor_count INTEGER,
            external_tracker  BOOLEAN,
            tracker_key       VARCHAR
        )
    """)


def _table_cols(conn: duckdb.DuckDBPyConnection, table: str) -> list[str]:
    return [r[1] for r in conn.execute(f"PRAGMA table_info('{table}')").fetchall()]


def _insert_df(conn: duckdb.DuckDBPyConnection, table: str, df: "pd.DataFrame") -> None:
    """INSERT only the columns that exist in both the table and the DataFrame."""
    tbl_cols = _table_cols(conn, table)
    common   = [c for c in tbl_cols if c in df.columns]
    col_list = ", ".join(common)
    conn.execute(f"INSERT INTO {table} ({col_list}) SELECT {col_list} FROM df")


def write_repo(
    conn: duckdb.DuckDBPyConnection,
    slug: str,
    prs: list[dict],
    releases: list[dict],
    issues: list[dict],
    meta: dict,
    window_start: str | None = None,
    window_end: str | None = None,
) -> None:
    """Upsert all data for one repo. Safe to call multiple times.

    If window_start/window_end are given, only DELETE rows within that date range
    (append mode) — preserving existing data outside the window. This lets a narrow
    re-fetch extend post-adoption coverage without wiping pre-adoption records.
    """
    if window_start and window_end:
        conn.execute(
            "DELETE FROM raw.pull_requests WHERE repo_slug = ?"
            " AND merged_at >= ? AND merged_at <= ?",
            [slug, window_start, window_end],
        )
        conn.execute(
            "DELETE FROM raw.releases WHERE repo_slug = ?"
            " AND published_at >= ? AND published_at <= ?",
            [slug, window_start, window_end],
        )
        conn.execute(
            "DELETE FROM raw.bug_issues WHERE repo_slug = ?"
            " AND closed_at >= ? AND closed_at <= ?",
            [slug, window_start, window_end],
        )
    else:
        for table in ("raw.pull_requests", "raw.releases", "raw.bug_issues"):
            conn.execute(f"DELETE FROM {table} WHERE repo_slug = ?", [slug])

    if prs:
        df = pd.DataFrame(prs)
        _insert_df(conn, "raw.pull_requests", df)
    if releases:
        df = pd.DataFrame(releases)
        _insert_df(conn, "raw.releases", df)
    if issues:
        df = pd.DataFrame(issues)
        _insert_df(conn, "raw.bug_issues", df)

    # Metadata: preserve any columns not produced by fetch_repo_meta (e.g. ai_tier, external_tracker)
    existing_row = conn.execute(
        "SELECT * FROM raw.repo_metadata WHERE repo_slug = ?", [slug]
    ).fetchone()
    existing_cols = _table_cols(conn, "raw.repo_metadata")
    existing = dict(zip(existing_cols, existing_row)) if existing_row else {}

    conn.execute("DELETE FROM raw.repo_metadata WHERE repo_slug = ?", [slug])
    row = {**meta}
    # Carry forward any extra columns the ingest pipeline doesn't set
    for col in existing_cols:
        if col not in row:
            row[col] = existing.get(col)
    df = pd.DataFrame([row])
    _insert_df(conn, "raw.repo_metadata", df)


def get_done_set(conn: duckdb.DuckDBPyConnection) -> set[str]:
    """Repos with created_at_repo populated are considered fully ingested."""
    rows = conn.execute(
        "SELECT repo_slug FROM raw.repo_metadata WHERE created_at_repo IS NOT NULL"
    ).fetchall()
    return {r[0] for r in rows}


# ─────────────────────────────────────────────────────────────────────────────
# Per-repo orchestration
# ─────────────────────────────────────────────────────────────────────────────

_results: list[tuple] = []   # (slug, prs, releases, issues, meta)
_counter = 0


async def process_repo(
    session: aiohttp.ClientSession,
    rl: RateLimiter,
    sem: asyncio.Semaphore,
    search_sem: asyncio.Semaphore,
    slug: str,
    ecosystem: str,
    idx: int,
    total: int,
    done_set: set[str],
    force: bool,
    start: str,
    end: str,
) -> None:
    global _counter
    if not force and slug in done_set:
        _counter += 1
        return

    owner, repo = slug.split("/", 1)
    try:
        prs      = await fetch_prs(session, search_sem, owner, repo, start, end)
        releases = await fetch_releases(session, rl, sem, owner, repo, start, end)
        issues   = await fetch_bug_issues(session, search_sem, owner, repo, start, end)
        meta     = await fetch_repo_meta(session, rl, sem, owner, repo, ecosystem)
    except Exception as exc:
        print(f"[{idx:03d}/{total}] {slug}  ERROR: {exc}", flush=True)
        return

    _results.append((slug, prs, releases, issues, meta))
    _counter += 1
    print(
        f"[{_counter:03d}/{total}] {slug}  "
        f"PRs={len(prs)}  Rels={len(releases)}  Issues={len(issues)}  "
        f"contrib={meta.get('contributor_count')}",
        flush=True,
    )


# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--repos", nargs="+", metavar="OWNER/REPO",
                   help="Re-ingest only these repos (implies --force for the named repos)")
    p.add_argument("--window", nargs=2, metavar=("START", "END"),
                   default=[DEFAULT_START, DEFAULT_END],
                   help="Date window YYYY-MM-DD YYYY-MM-DD (default: 2022-01-01 2024-12-31)")
    p.add_argument("--force", action="store_true",
                   help="Re-fetch all repos even if already in DB checkpoint")
    return p.parse_args()


async def _main() -> None:
    args = parse_args()
    start, end = args.window[0], args.window[1]

    # Build (slug, ecosystem) work list
    # repos_full.py has FULL_REPOS as a flat list; we need ecosystems from DB or a mapping.
    # Load ecosystem mapping from DB if available, otherwise from a bundled dict.
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(str(DB_PATH))
    init_schema(conn)

    try:
        eco_map: dict[str, str] = dict(
            conn.execute("SELECT repo_slug, ecosystem FROM raw.repo_metadata").fetchall()
        )
    except Exception:
        eco_map = {}

    # Fallback ecosystem mapping (used on first run before any metadata exists)
    # Derived from repos_full.py structure — maintain in sync with that file.
    DEFAULT_ECO_MAP: dict[str, str] = {}
    from repos_full import FULL_REPOS as _all
    # We can't know ecosystem without the original sample labels, so read from
    # any existing metadata first, then leave unknown as "Unknown".
    # On a first-ever run the caller should set ECOSYSTEM in repos_full.py or
    # pre-populate from the JSON metadata file written by sample_repos.py.
    meta_path = DB_PATH.parent / "repo_metadata.json"
    if meta_path.exists():
        raw_meta = json.loads(meta_path.read_text())
        DEFAULT_ECO_MAP = {r["slug"]: r["ecosystem"] for r in raw_meta}

    done_set = get_done_set(conn)
    conn.close()

    if args.repos:
        work = [(s, eco_map.get(s) or DEFAULT_ECO_MAP.get(s, "Unknown")) for s in args.repos]
        force = True
    else:
        work = [(s, eco_map.get(s) or DEFAULT_ECO_MAP.get(s, "Unknown")) for s in FULL_REPOS]
        force = args.force

    total    = len(work)
    resuming = len(done_set) if not force else 0
    if resuming:
        print(f"Resuming: {resuming}/{total} repos already in DB checkpoint.")
    print(f"Window: {start} → {end}")
    print(f"Repos to fetch: {sum(1 for s, _ in work if force or s not in done_set)}/{total}\n")

    sem        = asyncio.Semaphore(CONCURRENCY)
    search_sem = asyncio.Semaphore(1)
    rl         = RateLimiter()

    connector = aiohttp.TCPConnector(limit=CONCURRENCY + 4, ttl_dns_cache=300)
    async with aiohttp.ClientSession(headers=HEADERS, connector=connector) as session:
        tasks = [
            process_repo(
                session, rl, sem, search_sem,
                slug, eco, idx, total, done_set, force, start, end,
            )
            for idx, (slug, eco) in enumerate(work, 1)
        ]
        await asyncio.gather(*tasks)

    if not _results:
        print("Nothing new to write.")
        return

    print(f"\nWriting {len(_results)} repos to {DB_PATH} …")
    conn = duckdb.connect(str(DB_PATH))
    append_mode = bool(args.repos)  # narrow re-fetches: keep data outside the window
    for slug, prs, releases, issues, meta in _results:
        write_repo(
            conn, slug, prs, releases, issues, meta,
            window_start=start if append_mode else None,
            window_end=end   if append_mode else None,
        )
    conn.close()

    total_prs = sum(len(r[1]) for r in _results)
    total_rel = sum(len(r[2]) for r in _results)
    total_iss = sum(len(r[3]) for r in _results)
    print(f"Done. Wrote: {total_prs:,} PRs  {total_rel:,} releases  {total_iss:,} bug issues")


def main() -> None:
    asyncio.run(_main())


if __name__ == "__main__":
    main()
