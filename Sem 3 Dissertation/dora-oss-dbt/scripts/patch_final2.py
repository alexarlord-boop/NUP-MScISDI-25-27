#!/usr/bin/env python3
"""
Final 2-repo patch:
  gammons/ultralist   → gofiber/fiber  (Go)
  greenrobot/EventBus → google/gson    (Java)
"""
import asyncio, json, os, sys, time
from pathlib import Path

import aiohttp, duckdb, pandas as pd
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")
sys.path.insert(0, str(Path(__file__).parent))
import ingest

TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set")

DB_PATH = Path(__file__).parent.parent / "data" / "warehouse.duckdb"

REPLACEMENTS = [
    ("gofiber/fiber",  "gammons/ultralist",   "Go"),
    ("google/gson",    "greenrobot/EventBus", "Java"),
]

NON_CODE = {"HTML","CSS","SCSS","Less","Markdown","TeX","PostScript",
            "Jupyter Notebook","RMarkdown","reStructuredText","XML"}

SESSION_TIMEOUT = aiohttp.ClientTimeout(total=120, connect=10, sock_read=90)
HEADERS_SYNC = {"Authorization": f"token {TOKEN}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28"}


def fetch_meta(slug, ecosystem):
    import requests as req
    r     = req.get(f"https://api.github.com/repos/{slug}", headers=HEADERS_SYNC, timeout=15).json()
    langs = req.get(f"https://api.github.com/repos/{slug}/languages", headers=HEADERS_SYNC, timeout=15).json()
    code  = {k: v for k, v in langs.items() if k not in NON_CODE}
    total = sum(langs.values()) or 1
    lang_pct = {k: round(100*v/total, 1) for k, v in sorted(langs.items(), key=lambda x: -x[1])[:5]}
    primary  = max(code, key=code.get) if code else None
    return {"repo_slug": slug, "ecosystem": ecosystem,
            "stars": r.get("stargazers_count"), "forks": r.get("forks_count"),
            "primary_lang": primary, "lang_pct_json": json.dumps(lang_pct)}


async def _main():
    sem = asyncio.Semaphore(ingest.CONCURRENCY)
    search_sem = asyncio.Semaphore(1)
    rl  = ingest.RateLimiter()
    prs_rows, rel_rows, iss_rows = [], [], []

    connector = aiohttp.TCPConnector(limit=ingest.CONCURRENCY + 4, ttl_dns_cache=300)
    async with aiohttp.ClientSession(headers=ingest.HEADERS, connector=connector,
                                     timeout=SESSION_TIMEOUT) as session:
        for new_slug, old_slug, _ in REPLACEMENTS:
            owner, repo = new_slug.split("/", 1)
            print(f"  Fetching {new_slug} …", flush=True)
            try:
                prs    = await ingest.fetch_prs(session, search_sem, owner, repo)
                rels   = await ingest.fetch_releases(session, rl, sem, owner, repo)
                issues = await ingest.fetch_bug_issues(session, search_sem, owner, repo)
            except Exception as exc:
                print(f"    ERROR: {exc}", flush=True); continue
            prs_rows.extend(prs); rel_rows.extend(rels); iss_rows.extend(issues)
            print(f"    PRs={len(prs)}  Rels={len(rels)}  Issues={len(issues)}", flush=True)

    print("\nFetching metadata …")
    meta_rows = [fetch_meta(s, e) for s, _, e in REPLACEMENTS]

    print(f"\nWriting to {DB_PATH} …")
    conn = duckdb.connect(str(DB_PATH))
    all_slugs = [s for pair in REPLACEMENTS for s in (pair[0], pair[1])]
    for table, rows in [("raw.pull_requests", prs_rows),
                        ("raw.releases",      rel_rows),
                        ("raw.bug_issues",    iss_rows)]:
        for s in all_slugs:
            conn.execute(f"DELETE FROM {table} WHERE repo_slug = ?", [s])
        if rows:
            df = pd.DataFrame(rows)
            conn.execute(f"INSERT INTO {table} SELECT * FROM df")
            print(f"  {table}: +{len(df):,} rows")

    for s in all_slugs:
        conn.execute("DELETE FROM raw.repo_metadata WHERE repo_slug = ?", [s])
    meta_df = pd.DataFrame(meta_rows)
    conn.execute("INSERT INTO raw.repo_metadata SELECT * FROM meta_df")
    print(f"  raw.repo_metadata: {conn.execute('SELECT COUNT(*) FROM raw.repo_metadata').fetchone()[0]} rows total")
    conn.close()
    print("Done.")


if __name__ == "__main__":
    asyncio.run(_main())
