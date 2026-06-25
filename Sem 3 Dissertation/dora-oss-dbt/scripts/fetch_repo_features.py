#!/usr/bin/env python3
"""
Fetch two extra per-repo fields missing from raw.repo_metadata:
  - created_at_repo  (YYYY-MM-DD — repo creation date)
  - contributor_count (total unique contributors; Link-header trick, capped at ~5000)

Usage:
    .venv/bin/python scripts/fetch_repo_features.py
"""
import asyncio, os, re, signal, subprocess, sys, time
from pathlib import Path

import aiohttp
import duckdb
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")
TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set")

DB_PATH = Path(__file__).parent.parent / "data" / "warehouse.duckdb"
HEADERS = {
    "Authorization":        f"token {TOKEN}",
    "Accept":               "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}
TIMEOUT      = aiohttp.ClientTimeout(total=30, connect=10, sock_read=20)
CONCURRENCY  = 6
RATE_DELAY   = 0.15   # seconds between requests per semaphore slot


def kill_lock_holders():
    try:
        res = subprocess.run(["lsof", str(DB_PATH)], capture_output=True, text=True)
        for line in res.stdout.splitlines()[1:]:
            parts = line.split()
            if len(parts) > 1:
                pid = int(parts[1])
                if pid != os.getpid():
                    try: os.kill(pid, signal.SIGTERM)
                    except ProcessLookupError: pass
    except Exception: pass


async def fetch_one(session: aiohttp.ClientSession, sem: asyncio.Semaphore,
                    owner: str, repo: str) -> dict:
    result = {"created_at_repo": None, "contributor_count": None}

    async with sem:
        # 1 — repo metadata (creation date)
        await asyncio.sleep(RATE_DELAY)
        try:
            async with session.get(
                f"https://api.github.com/repos/{owner}/{repo}", timeout=TIMEOUT
            ) as r:
                if r.status == 200:
                    data = await r.json(content_type=None)
                    result["created_at_repo"] = (data.get("created_at") or "")[:10]
                elif r.status == 403:
                    await asyncio.sleep(int(r.headers.get("Retry-After", 60)))
        except Exception:
            pass

        # 2 — contributor count via Link header
        await asyncio.sleep(RATE_DELAY)
        try:
            async with session.get(
                f"https://api.github.com/repos/{owner}/{repo}/contributors",
                params={"per_page": 1, "anon": "true"},
                timeout=TIMEOUT,
            ) as r:
                if r.status == 200:
                    link = r.headers.get("Link", "")
                    m = re.search(r'page=(\d+)>;\s*rel="last"', link)
                    if m:
                        result["contributor_count"] = int(m.group(1))
                    else:
                        items = await r.json(content_type=None)
                        result["contributor_count"] = len(items) if isinstance(items, list) else 1
                elif r.status == 204:
                    result["contributor_count"] = 0
                elif r.status == 403:
                    await asyncio.sleep(int(r.headers.get("Retry-After", 60)))
        except Exception:
            pass

    return result


async def _main():
    conn_r  = duckdb.connect(str(DB_PATH), read_only=True)
    slugs   = [r[0] for r in conn_r.execute(
        "SELECT repo_slug FROM raw.repo_metadata ORDER BY repo_slug"
    ).fetchall()]
    conn_r.close()
    print(f"Fetching features for {len(slugs)} repos (CONCURRENCY={CONCURRENCY}) …\n")

    sem       = asyncio.Semaphore(CONCURRENCY)
    results   = {}
    connector = aiohttp.TCPConnector(limit=CONCURRENCY + 2, ttl_dns_cache=300)

    async with aiohttp.ClientSession(headers=HEADERS, connector=connector) as session:
        # Process in chunks so we don't fire 300 coroutines at once
        CHUNK = 30
        for start in range(0, len(slugs), CHUNK):
            chunk  = slugs[start:start + CHUNK]
            tasks  = [
                asyncio.create_task(fetch_one(session, sem, *s.split("/", 1)))
                for s in chunk
            ]
            chunk_results = await asyncio.gather(*tasks, return_exceptions=True)
            for slug, res in zip(chunk, chunk_results):
                if isinstance(res, Exception):
                    print(f"  ERROR {slug}: {res}", flush=True)
                    results[slug] = {"created_at_repo": None, "contributor_count": None}
                else:
                    results[slug] = res
            done = min(start + CHUNK, len(slugs))
            print(f"  {done}/{len(slugs)} fetched", flush=True)

    # Write to DB
    kill_lock_holders()
    time.sleep(0.5)
    conn = duckdb.connect(str(DB_PATH))
    cols = {r[0] for r in conn.execute("DESCRIBE raw.repo_metadata").fetchall()}
    if "created_at_repo"   not in cols:
        conn.execute("ALTER TABLE raw.repo_metadata ADD COLUMN created_at_repo VARCHAR DEFAULT NULL")
    if "contributor_count" not in cols:
        conn.execute("ALTER TABLE raw.repo_metadata ADD COLUMN contributor_count INTEGER DEFAULT NULL")

    updated = 0
    for slug, vals in results.items():
        conn.execute(
            "UPDATE raw.repo_metadata SET created_at_repo=?, contributor_count=? WHERE repo_slug=?",
            [vals["created_at_repo"], vals["contributor_count"], slug],
        )
        if vals["created_at_repo"] or vals["contributor_count"]:
            updated += 1

    n_contrib = conn.execute(
        "SELECT COUNT(*) FROM raw.repo_metadata WHERE contributor_count IS NOT NULL"
    ).fetchone()[0]
    n_age = conn.execute(
        "SELECT COUNT(*) FROM raw.repo_metadata WHERE created_at_repo IS NOT NULL"
    ).fetchone()[0]
    conn.close()
    print(f"\nDone. contributor_count filled: {n_contrib}/300  created_at_repo: {n_age}/300")


if __name__ == "__main__":
    asyncio.run(_main())
