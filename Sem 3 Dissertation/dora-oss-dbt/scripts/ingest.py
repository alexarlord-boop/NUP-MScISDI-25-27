#!/usr/bin/env python3
"""
Fetch GitHub data for pilot repos and load into DuckDB raw schema.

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
from repos import PILOT_REPOS

TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set — copy .env.example to .env and add your token.")

BASE_URL     = "https://api.github.com"
GRAPHQL_URL  = "https://api.github.com/graphql"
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

# GraphQL query: merged PRs ordered by CREATED_AT DESC.
# MERGED_AT is not a valid PullRequestOrderField in GitHub's schema.
# We stop when createdAt drops below a 6-month buffer before WINDOW_START,
# then filter on mergedAt in-memory.
_PR_QUERY = """
query($owner: String!, $name: String!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequests(
      first: 100,
      after: $cursor,
      states: [MERGED],
      orderBy: {field: CREATED_AT, direction: DESC}
    ) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number
        createdAt
        mergedAt
        labels(first: 20) { nodes { name } }
      }
    }
  }
}
"""
# Stop paginating when createdAt falls below this — 6-month buffer before WINDOW_START
# to catch slow-moving PRs opened in mid-2021 but merged in early 2022.
_STOP_BEFORE = "2021-07-01T00:00:00Z"


def _respect_rate_limit(resp: requests.Response):
    remaining = int(resp.headers.get("X-RateLimit-Remaining", 999))
    if remaining < 20:
        reset_at = int(resp.headers.get("X-RateLimit-Reset", time.time() + 60))
        wait = max(1, reset_at - time.time()) + 2
        print(f"    [rate limit] {remaining} requests left — sleeping {wait:.0f}s")
        time.sleep(wait)


def get_pages(url: str, params: dict = None) -> list:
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
            break  # final page
    return results


def _graphql(query: str, variables: dict) -> dict:
    resp = session.post(GRAPHQL_URL, json={"query": query, "variables": variables})
    resp.raise_for_status()
    _respect_rate_limit(resp)
    data = resp.json()
    if "errors" in data:
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data["data"]


def fetch_prs(owner: str, repo: str) -> list:
    """Fetch merged PRs via GraphQL ordered by CREATED_AT DESC.
    Stops when createdAt drops below _STOP_BEFORE (6 months before window),
    then filters by mergedAt in-memory to get only 2022-2024 PRs.
    """
    rows, cursor = [], None
    while True:
        data = _graphql(_PR_QUERY, {"owner": owner, "name": repo, "cursor": cursor})
        pr_conn = data["repository"]["pullRequests"]

        done = False
        for pr in pr_conn["nodes"]:
            if pr["createdAt"] < _STOP_BEFORE:
                done = True   # ordered DESC by createdAt: everything older is irrelevant
                break
            merged_at = pr.get("mergedAt")
            if not merged_at:
                continue
            if merged_at < WINDOW_START or merged_at > WINDOW_END:
                continue
            rows.append({
                "repo_slug": f"{owner}/{repo}",
                "number":     pr["number"],
                "created_at": pr["createdAt"],
                "merged_at":  merged_at,
                "labels":     [lbl["name"] for lbl in pr["labels"]["nodes"]],
            })

        if done or not pr_conn["pageInfo"]["hasNextPage"]:
            break
        cursor = pr_conn["pageInfo"]["endCursor"]

    return rows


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
            "repo_slug":  f"{owner}/{repo}",
            "tag_name":   r["tag_name"],
            "published_at": pub,
        })
    return rows


def fetch_bug_issues(owner: str, repo: str) -> list:
    raw = get_pages(
        f"{BASE_URL}/repos/{owner}/{repo}/issues",
        {"state": "closed", "labels": "bug"},
    )
    rows = []
    for issue in raw:
        if "pull_request" in issue:   # issues endpoint mixes in PRs
            continue
        created = issue.get("created_at", "")
        closed  = issue.get("closed_at")
        if not closed or created < WINDOW_START or created > WINDOW_END:
            continue
        rows.append({
            "repo_slug":  f"{owner}/{repo}",
            "number":     issue["number"],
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
            print(f"  Warning: no rows for raw.{table} — table created empty")
            conn.execute(f"DROP TABLE IF EXISTS raw.{table}")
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
        issues = fetch_bug_issues(owner, repo)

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
