#!/usr/bin/env python3
"""
Patch: fetch data for the 10 replacement repos (post-window / invalid repos
removed from the sample) and swap their metadata rows in warehouse.duckdb.

Old slugs (still in repo_metadata, zero activity data):
  coleam00/context-engineering-intro → huggingface/transformers  (Python)
  yunjey/pytorch-tutorial            → pytest-dev/pytest          (Python)
  nashsu/llm_wiki                    → prisma/prisma              (TypeScript)
  upstash/context7                   → supabase/supabase          (TypeScript)
  tophubs/TopList                    → traefik/traefik            (Go)
  agentgateway/agentgateway          → nushell/nushell            (Rust)
  cocoindex-io/cocoindex             → bytecodealliance/wasmtime  (Rust)
  microsoft/edit                     → tokio-rs/tracing           (Rust)
  java-decompiler/jd-gui             → apache/dubbo               (Java)
  ktor/ktor                          → ktorio/ktor                (Java)

Usage:
    .venv/bin/python scripts/patch_new_repos.py
"""
import asyncio
import json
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
import ingest

TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set")

DB_PATH = Path(__file__).parent.parent / "data" / "warehouse.duckdb"

# (new_slug, old_slug, ecosystem)
REPLACEMENTS = [
    ("huggingface/transformers",        "coleam00/context-engineering-intro", "Python"),
    ("pytest-dev/pytest",               "yunjey/pytorch-tutorial",            "Python"),
    ("prisma/prisma",                   "nashsu/llm_wiki",                    "TypeScript"),
    ("supabase/supabase",               "upstash/context7",                   "TypeScript"),
    ("traefik/traefik",                 "tophubs/TopList",                    "Go"),
    ("nushell/nushell",                 "agentgateway/agentgateway",          "Rust"),
    ("bytecodealliance/wasmtime",       "cocoindex-io/cocoindex",             "Rust"),
    ("tokio-rs/tracing",                "microsoft/edit",                     "Rust"),
    ("apache/dubbo",                    "java-decompiler/jd-gui",             "Java"),
    ("ktorio/ktor",                     "ktor/ktor",                          "Java"),
]

NON_CODE = {
    "HTML", "CSS", "SCSS", "Less", "Markdown", "TeX", "PostScript",
    "Jupyter Notebook", "RMarkdown", "reStructuredText", "XML",
}

SESSION_TIMEOUT = aiohttp.ClientTimeout(total=120, connect=10, sock_read=90)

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
    code = {k: v for k, v in langs_raw.items() if k not in NON_CODE}
    total_all = sum(langs_raw.values()) or 1
    lang_pct = {k: round(100 * v / total_all, 1) for k, v in
                sorted(langs_raw.items(), key=lambda x: -x[1])[:5]}
    primary = max(code, key=code.get) if code else None
    return {
        "repo_slug":     slug,
        "ecosystem":     ecosystem,
        "stars":         r.get("stargazers_count"),
        "forks":         r.get("forks_count"),
        "primary_lang":  primary,
        "lang_pct_json": json.dumps(lang_pct),
    }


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
                issues = await ingest.fetch_bug_issues(session, search_sem, owner, repo)
            except Exception as exc:
                print(f"    ERROR: {exc}", flush=True)
                continue
            prs_rows.extend(prs)
            rel_rows.extend(rels)
            iss_rows.extend(issues)
            print(f"    PRs={len(prs)}  Rels={len(rels)}  Issues={len(issues)}", flush=True)

    # Sync metadata fetch (low rate-limit risk, 10 repos only)
    print("\nFetching metadata …")
    meta_rows = []
    for new_slug, _, ecosystem in REPLACEMENTS:
        print(f"  {new_slug}", flush=True)
        try:
            meta_rows.append(fetch_repo_metadata(new_slug, ecosystem))
            time.sleep(0.5)
        except Exception as exc:
            print(f"    ERROR: {exc}", flush=True)

    print(f"\nAppending to {DB_PATH} …")
    conn = duckdb.connect(str(DB_PATH))

    old_slugs = [old for _, old, _ in REPLACEMENTS]
    new_slugs = [new for new, _, _ in REPLACEMENTS]

    for table, rows, id_col in [
        ("raw.pull_requests", prs_rows, "repo_slug"),
        ("raw.releases",      rel_rows, "repo_slug"),
        ("raw.bug_issues",    iss_rows, "repo_slug"),
    ]:
        for s in old_slugs + new_slugs:
            conn.execute(f"DELETE FROM {table} WHERE {id_col} = ?", [s])
        if rows:
            df = pd.DataFrame(rows)
            conn.execute(f"INSERT INTO {table} SELECT * FROM df")
            print(f"  {table}: +{len(df):,} rows")
        else:
            print(f"  {table}: 0 rows")

    # Swap metadata
    for s in old_slugs + new_slugs:
        conn.execute("DELETE FROM raw.repo_metadata WHERE repo_slug = ?", [s])
    if meta_rows:
        meta_df = pd.DataFrame(meta_rows)
        conn.execute("INSERT INTO raw.repo_metadata SELECT * FROM meta_df")
        print(f"  raw.repo_metadata: +{len(meta_df)} rows")

    total_repos = conn.execute("SELECT COUNT(*) FROM raw.repo_metadata").fetchone()[0]
    print(f"  raw.repo_metadata total: {total_repos}")

    conn.close()
    print("Done.")


def main():
    asyncio.run(_main())


if __name__ == "__main__":
    main()
