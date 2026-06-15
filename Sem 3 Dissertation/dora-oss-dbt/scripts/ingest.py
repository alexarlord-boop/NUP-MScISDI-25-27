#!/usr/bin/env python3
"""
Fetch GitHub data for N=300 repos and load into DuckDB raw schema.

Usage (from project root):
    cp .env.example .env   # fill in GITHUB_TOKEN
    python scripts/ingest.py

Output: data/warehouse.duckdb
    raw.pull_requests  — merged PRs in 2022-2024 window
    raw.releases       — published non-prerelease releases in 2022-2024 window
    raw.bug_issues     — closed bug-labelled issues in 2022-2024 window
"""
import os
import sys
import time
import duckdb
import requests
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

sys.path.insert(0, str(Path(__file__).parent))
from repos_full import FULL_REPOS as PILOT_REPOS

TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set — copy .env.example to .env and add your token.")

BASE_URL     = "https://api.github.com"
WINDOW_START = "2022-01-01T00:00:00Z"
WINDOW_END   = "2024-12-31T23:59:59Z"
MAX_PAGES    = 15   # cap for REST endpoints (releases, issues)
DB_PATH      = Path(__file__).parent.parent / "data" / "warehouse.duckdb"

session = requests.Session()
session.headers.update({
    "Authorization": f"token {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
})


def _respect_rate_limit(resp: requests.Response):
    remaining = int(resp.headers.get("X-RateLimit-Remaining", 999))
    if remaining < 10:
        reset_at = int(resp.headers.get("X-RateLimit-Reset", time.time() + 60))
        wait = max(1, reset_at - time.time()) + 2
        print(f"    [rate limit] {remaining} left — sleeping {wait:.0f}s")
        time.sleep(wait)


def get_pages(url: str, params: dict = None) -> list:
    """Generic paginator for REST endpoints. Hard cap at MAX_PAGES."""
    params = {**(params or {}), "per_page": 100}
    results = []
    for page in range(1, MAX_PAGES + 1):
        params["page"] = page
        resp = session.get(url, params=params)
        if resp.status_code == 404:
            return results
        resp.raise_for_status()
        _respect_rate_limit(resp)
        data = resp.json()
        if not data:
            break
        results.extend(data)
        if len(data) < 100:
            break
    return results


def fetch_prs(owner: str, repo: str) -> list:
    """Fetch merged PRs via the Search API with an explicit merged: date filter.

    The Search API accepts merged:YYYY-MM-DD..YYYY-MM-DD, returning up to 1000
    results per query. We split by year to triple the effective cap (3000 PRs
    across 2022-2024). That is more than enough for stable median lead-time
    estimation. The Search API rate limit is 30 req/min; we sleep 2s between
    pages to stay well under it.
    """
    all_rows = []
    for year in (2022, 2023, 2024):
        q = (
            f"repo:{owner}/{repo} "
            f"type:pr is:merged "
            f"merged:{year}-01-01..{year}-12-31"
        )
        year_rows = []
        for page in range(1, 11):   # 10 pages × 100 = 1 000 (Search API hard cap)
            resp = session.get(
                f"{BASE_URL}/search/issues",
                params={"q": q, "per_page": 100, "page": page, "sort": "updated"},
            )
            if resp.status_code in (422, 404):
                break
            resp.raise_for_status()
            _respect_rate_limit(resp)
            items = resp.json().get("items", [])
            for item in items:
                merged_at = (item.get("pull_request") or {}).get("merged_at")
                if not merged_at:
                    continue
                year_rows.append({
                    "repo_slug": f"{owner}/{repo}",
                    "number":     item["number"],
                    "created_at": item["created_at"],
                    "merged_at":  merged_at,
                    "labels":     [lbl["name"] for lbl in item.get("labels", [])],
                })
            if len(items) < 100:
                break
            time.sleep(2)   # stay under Search API secondary rate limit

        print(f"    {year}: {len(year_rows)} PRs")
        all_rows.extend(year_rows)

    return all_rows


def fetch_releases(owner: str, repo: str) -> list:
    raw = get_pages(f"{BASE_URL}/repos/{owner}/{repo}/releases")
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


# Curated per-repo bug labels (discovered via discover_labels.py).
# Only actual defect-tracking labels — debug tooling, workflow statuses, and
# feature-area labels that matched the keyword scan are excluded.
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
    "celery/celery":             ["Issue Type: Bug Report", "Issue Type: Regression",
                                  "Worker Crashes"],
    "scrapy/scrapy":             ["bug"],
    "apache/kafka":              [],   # no bug label on GitHub; MTTR will be null
    "hashicorp/terraform":       ["bug", "crash", "regression"],
    "neovim/neovim":             ["bug-crash", "bug-regression", "bug-vim"],
    "moby/moby":                 ["kind/bug", "kind/bugfix", "kind/regression"],
    "helm/helm":                 ["bug"],
}


def fetch_bug_issues(owner: str, repo: str) -> list:
    """Try each repo-specific bug label and union results by issue number."""
    slug = f"{owner}/{repo}"
    labels = REPO_BUG_LABELS.get(slug, ["bug"])   # fallback for any unlisted repo

    seen: set[int] = set()
    rows: list = []

    for label in labels:
        raw = get_pages(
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
                "repo_slug":  f"{owner}/{repo}",
                "number":     num,
                "created_at": created,
                "closed_at":  closed,
            })

    return rows


def load_to_duckdb(all_prs: list, all_releases: list, all_issues: list):
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(str(DB_PATH))
    conn.execute("CREATE SCHEMA IF NOT EXISTS raw")

    def write(table: str, rows: list):
        if not rows:
            print(f"  Warning: no rows for raw.{table}")
            return
        df = pd.DataFrame(rows)
        conn.execute(f"CREATE OR REPLACE TABLE raw.{table} AS SELECT * FROM df")
        print(f"  raw.{table}: {len(df):,} rows")

    write("pull_requests", all_prs)
    write("releases",      all_releases)
    write("bug_issues",    all_issues)
    conn.close()


def main():
    all_prs, all_releases, all_issues = [], [], []
    n = len(PILOT_REPOS)

    for i, slug in enumerate(PILOT_REPOS, 1):
        owner, repo = slug.split("/")
        print(f"[{i:02d}/{n}] {slug}")

        prs    = fetch_prs(owner, repo)
        rels   = fetch_releases(owner, repo)
        issues = fetch_bug_issues(owner, repo)   # uses REPO_BUG_LABELS[slug]

        print(f"       PRs={len(prs)}  Releases={len(rels)}  Bug issues={len(issues)}")
        all_prs.extend(prs)
        all_releases.extend(rels)
        all_issues.extend(issues)

    print(f"\nTotals: {len(all_prs):,} PRs  {len(all_releases):,} releases  {len(all_issues):,} bug issues")
    print(f"Writing to {DB_PATH} ...")
    load_to_duckdb(all_prs, all_releases, all_issues)
    print("Done.")


if __name__ == "__main__":
    main()
