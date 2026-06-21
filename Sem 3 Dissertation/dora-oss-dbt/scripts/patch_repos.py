#!/usr/bin/env python3
"""
Targeted patch: fetch only the repos that errored in the main ingest run,
then APPEND (not replace) their rows into the existing DuckDB tables.

Handles two cases:
  - Renamed slugs: fetch under the new slug, but the REPO_ECOSYSTEM already
    has the new slug, so repo_metadata is already correct after repos_full.py fix.
  - Transient errors (network, 503, 504, 401): retry with same slug.

Also fetches scikit-learn/scikit-learn (new replacement for requests/requests duplicate).

Usage:
    .venv/bin/python scripts/patch_repos.py
"""
import asyncio
import os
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

DB_PATH = Path(__file__).parent.parent / "data" / "warehouse.duckdb"

# Repos to patch: (slug_to_fetch, old_slug_in_db_or_None)
# If old_slug is set, we also DELETE rows with that old slug before inserting.
PATCH_REPOS = [
    # ── Renamed slugs (old slug had 422; new slug is the real current location) ─
    ("redis/go-redis",              "go-redis/redis"),
    ("wasm-bindgen/wasm-bindgen",   "rustwasm/wasm-bindgen"),
    ("junit-team/junit-framework",  "junit-team/junit5"),
    ("assertj/assertj",             "assertj/assertj-core"),
    ("apache/incubator-seata",      "seata/seata"),
    # ── Transient errors (same slug, just retry) ─────────────────────────────
    ("samuelcolvin/dirty-equals",   None),
    ("apache/camel",                None),
    ("tokio-rs/tokio",              None),
    ("aio-libs/aiohttp",            None),
    ("elastic/elasticsearch",       None),
    ("quarkusio/quarkus",           None),
    ("microsoft/azurelinux",        None),
    ("DataDog/datadog-agent",       None),
    ("gradio-app/gradio",           None),
    ("keycloak/keycloak",           None),
    ("hashicorp/vault",             None),
    # ── New replacement repo ──────────────────────────────────────────────────
    ("scikit-learn/scikit-learn",   None),
]

# Session timeout — prevents hanging on flaky connections
SESSION_TIMEOUT = aiohttp.ClientTimeout(total=120, connect=10, sock_read=90)


async def _main() -> None:
    sem        = asyncio.Semaphore(ingest.CONCURRENCY)
    search_sem = asyncio.Semaphore(1)
    rl         = ingest.RateLimiter()

    prs_rows, rel_rows, iss_rows = [], [], []

    connector = aiohttp.TCPConnector(limit=ingest.CONCURRENCY + 4, ttl_dns_cache=300)
    async with aiohttp.ClientSession(
        headers=ingest.HEADERS, connector=connector, timeout=SESSION_TIMEOUT
    ) as session:
        for slug, old_slug in PATCH_REPOS:
            owner, repo = slug.split("/", 1)
            print(f"  Fetching {slug} …", flush=True)
            try:
                prs    = await ingest.fetch_prs(session, search_sem, owner, repo)
                rels   = await ingest.fetch_releases(session, rl, sem, owner, repo)
                issues = await ingest.fetch_bug_issues(session, search_sem, owner, repo)
            except Exception as exc:
                print(f"    ERROR: {exc}", flush=True)
                continue
            prs_rows.extend(prs)
            rel_rows.extend(rels)
            iss_rows.extend(issues)
            print(f"    PRs={len(prs)}  Rels={len(rels)}  Issues={len(issues)}", flush=True)

    print(f"\nAppending to {DB_PATH} …")
    conn = duckdb.connect(str(DB_PATH))

    for table, rows, id_col in [
        ("raw.pull_requests", prs_rows, "repo_slug"),
        ("raw.releases",      rel_rows, "repo_slug"),
        ("raw.bug_issues",    iss_rows, "repo_slug"),
    ]:
        # Delete stale rows for renamed slugs and any prior partial data
        all_slugs = [s for s, _ in PATCH_REPOS]
        old_slugs = [o for _, o in PATCH_REPOS if o]
        for s in all_slugs + old_slugs:
            conn.execute(f"DELETE FROM {table} WHERE {id_col} = '{s}'")

        if rows:
            df = pd.DataFrame(rows)
            conn.execute(f"INSERT INTO {table} SELECT * FROM df")
            print(f"  {table}: +{len(df):,} rows")
        else:
            print(f"  {table}: 0 rows (nothing to append)")

    # Patch repo_metadata: remove old slugs, old table has 300 rows from prior run.
    # The metadata for renamed repos still uses old slugs — update them.
    for new_slug, old_slug in PATCH_REPOS:
        if old_slug:
            conn.execute(
                "UPDATE raw.repo_metadata SET repo_slug = ? WHERE repo_slug = ?",
                [new_slug, old_slug]
            )
    # Insert metadata row for scikit-learn (new repo, not in table yet)
    import json, requests as req_lib
    r = req_lib.get(
        f"https://api.github.com/repos/scikit-learn/scikit-learn",
        headers={**ingest.HEADERS, "Authorization": f"token {TOKEN}"},
        timeout=15,
    ).json()
    langs_raw = req_lib.get(
        "https://api.github.com/repos/scikit-learn/scikit-learn/languages",
        headers={**ingest.HEADERS, "Authorization": f"token {TOKEN}"},
        timeout=15,
    ).json()
    NON_CODE = {"HTML","CSS","SCSS","Less","Markdown","TeX","PostScript",
                "Jupyter Notebook","RMarkdown","reStructuredText","XML"}
    code = {k: v for k, v in langs_raw.items() if k not in NON_CODE}
    total = sum(langs_raw.values()) or 1
    lang_pct = {k: round(100*v/total,1) for k,v in
                sorted(langs_raw.items(), key=lambda x:-x[1])[:5]}
    primary = max(code, key=code.get) if code else None
    meta_df = pd.DataFrame([{
        "repo_slug":    "scikit-learn/scikit-learn",
        "ecosystem":    "Python",
        "stars":        r.get("stargazers_count"),
        "forks":        r.get("forks_count"),
        "primary_lang": primary,
        "lang_pct_json": json.dumps(lang_pct),
    }])
    conn.execute("DELETE FROM raw.repo_metadata WHERE repo_slug = 'scikit-learn/scikit-learn'")
    conn.execute("INSERT INTO raw.repo_metadata SELECT * FROM meta_df")
    print("  raw.repo_metadata: patched renamed slugs + added scikit-learn")

    conn.close()
    print("Done.")


def main():
    asyncio.run(_main())


if __name__ == "__main__":
    main()
