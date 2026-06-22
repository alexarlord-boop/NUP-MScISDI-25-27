#!/usr/bin/env python3
"""
For every repo with 0 bug issues in the DB, fetch its full GitHub label list
and flag any label that looks like it tracks bugs/regressions/defects.

Output: data/discovered_bug_labels.json
  {
    "repo_slug": {
      "ecosystem": "Go",
      "candidate_labels": ["type: bug", "regression"],
      "all_labels": [...]
    },
    ...
  }

Usage:
    .venv/bin/python scripts/discover_bug_labels.py
"""
import asyncio
import json
import os
import re
import sys
import time
from pathlib import Path

import aiohttp
import duckdb
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set")

BASE_URL    = "https://api.github.com"
CONCURRENCY = 12
DB_PATH     = Path(__file__).parent.parent / "data" / "warehouse.duckdb"
OUT_PATH    = Path(__file__).parent.parent / "data" / "discovered_bug_labels.json"

HEADERS = {
    "Authorization":        f"token {TOKEN}",
    "Accept":               "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

# Patterns that indicate a bug-tracking label (case-insensitive)
BUG_PATTERNS = re.compile(
    r"(^bug$|bug[^a-z]|[^a-z]bug"
    r"|defect|regression|crash|fault|error"
    r"|type.*bug|kind.*bug|bug.*type|bug.*kind"
    r"|broken|fix.*needed|needs.*fix"
    r"|issue.*type.*bug|category.*bug)",
    re.IGNORECASE,
)


def looks_like_bug(label_name: str) -> bool:
    return bool(BUG_PATTERNS.search(label_name))


async def fetch_labels(
    session: aiohttp.ClientSession,
    sem: asyncio.Semaphore,
    slug: str,
) -> list[str]:
    url = f"{BASE_URL}/repos/{slug}/labels"
    labels = []
    page = 1
    async with sem:
        while True:
            async with session.get(url, params={"per_page": 100, "page": page}) as resp:
                remaining = int(resp.headers.get("X-RateLimit-Remaining", 999))
                if remaining < 10:
                    reset_at = int(resp.headers.get("X-RateLimit-Reset", time.time() + 60))
                    wait = max(1, reset_at - time.time()) + 2
                    print(f"  [rate-limit] sleeping {wait:.0f}s", flush=True)
                    await asyncio.sleep(wait)
                if resp.status in (404, 451, 409):
                    return []
                resp.raise_for_status()
                page_labels = await resp.json(content_type=None)
            if not page_labels:
                break
            labels.extend(lbl["name"] for lbl in page_labels)
            if len(page_labels) < 100:
                break
            page += 1
    return labels


async def _main() -> None:
    # Load repos with 0 bug issues
    conn = duckdb.connect(str(DB_PATH), read_only=True)
    rows = conn.execute("""
        SELECT m.repo_slug, m.ecosystem
        FROM raw.repo_metadata m
        LEFT JOIN raw.bug_issues b ON m.repo_slug = b.repo_slug
        GROUP BY m.repo_slug, m.ecosystem
        HAVING COUNT(b.number) = 0
        ORDER BY m.ecosystem, m.repo_slug
    """).fetchall()
    conn.close()

    print(f"Discovering labels for {len(rows)} repos with 0 bug issues …\n")

    results: dict = {}
    sem = asyncio.Semaphore(CONCURRENCY)
    connector = aiohttp.TCPConnector(limit=CONCURRENCY + 4, ttl_dns_cache=300)

    async with aiohttp.ClientSession(headers=HEADERS, connector=connector) as session:
        tasks = {
            slug: asyncio.create_task(fetch_labels(session, sem, slug))
            for slug, _ in rows
        }
        eco_map = {slug: eco for slug, eco in rows}

        for i, (slug, task) in enumerate(tasks.items(), 1):
            try:
                all_labels = await task
            except Exception as exc:
                print(f"[{i:03d}] {slug}  ERROR: {exc}", flush=True)
                continue

            candidates = [lbl for lbl in all_labels if looks_like_bug(lbl)]
            results[slug] = {
                "ecosystem":        eco_map[slug],
                "candidate_labels": candidates,
                "all_labels":       all_labels,
            }
            status = f"  candidates={candidates}" if candidates else "  (no candidates)"
            print(f"[{i:03d}/{len(rows)}] {slug}{status}", flush=True)

    OUT_PATH.write_text(json.dumps(results, indent=2))
    print(f"\nSaved → {OUT_PATH}")

    # Summary
    with_candidates = {s: v for s, v in results.items() if v["candidate_labels"]}
    without = {s: v for s, v in results.items() if not v["candidate_labels"]}
    print(f"\n=== Summary ===")
    print(f"Repos with candidate bug labels : {len(with_candidates)}")
    print(f"Repos with no bug-like labels   : {len(without)}")

    print("\n--- Candidate label mapping (paste into REPO_BUG_LABELS) ---")
    for slug, v in sorted(with_candidates.items(), key=lambda x: x[1]["ecosystem"]):
        labels_str = json.dumps(v["candidate_labels"])
        print(f'    "{slug}": {labels_str},')

    print("\n--- Repos with truly no bug labels (likely external tracker) ---")
    for slug, v in sorted(without.items(), key=lambda x: x[1]["ecosystem"]):
        print(f"  {slug}  ({v['ecosystem']})")


if __name__ == "__main__":
    asyncio.run(_main())
