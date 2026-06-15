#!/usr/bin/env python3
"""
Stratified random sample of ~300 GitHub repositories for the N=300 study.

Stratification:
  - 6 language cohorts  (Python 60 · JS 30 · TS 30 · Go 60 · Rust 60 · Java 60)
  - 4 star brackets per cohort (100-499 · 500-1999 · 2000-9999 · 10000+)
    so the sample spans the full popularity range, not just mega-repos.

Filters applied to every candidate:
  - public, not a fork, not archived
  - pushed after 2022-01-01  (active in study window)
  - has GitHub Issues enabled
  - size >= 50 KB  (not an empty/stub repo)

Output:
  scripts/candidate_repos.json  — full metadata, commit for reproducibility
  Printed FULL_REPOS list       — paste into a new repos_full.py

Usage (from project root):
  python scripts/sample_repos.py
"""

import json
import math
import os
import random
import sys
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")
TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set — copy .env.example to .env and add your token.")

BASE_URL     = "https://api.github.com"
PUSHED_AFTER = "2022-01-01"
SEED         = 42          # fixed for reproducibility

session = requests.Session()
session.headers.update({
    "Authorization":       f"token {TOKEN}",
    "Accept":              "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
})

# (display_name, GitHub language filter, target_n)
ECOSYSTEMS = [
    ("Python",     "Python",     60),
    ("JavaScript", "JavaScript", 30),
    ("TypeScript", "TypeScript", 30),
    ("Go",         "Go",         60),
    ("Rust",       "Rust",       60),
    ("Java",       "Java",       60),
]

# Quality floor — filters out tiny, docs-only, and single-author repos
MIN_FORKS = 15     # must have at least 15 forks (community engagement)
MIN_SIZE_KB = 500  # must be >= 500 KB (filters docs/list/stub repos)

# Star brackets with target allocation weights (must sum to 1.0)
# Floor raised to 300 stars — 100-299 range is dominated by research code and
# personal projects with insufficient PR volume for reliable DORA estimation.
STAR_BRACKETS = [
    (300,    999,  0.25),
    (1000,  4999,  0.30),
    (5000, 19999,  0.30),
    (20_000, None, 0.15),   # None → no upper bound
]

# Repos known to not use the standard GitHub PR/Issue workflow
KNOWN_MIRRORS = {
    "golang/go",        # Gerrit mirror — no merged PRs on GitHub
    "torvalds/linux",   # not using GitHub workflow
    "chromium/chromium",
    "llvm/llvm-project",
}


# ---------------------------------------------------------------------------
# API helpers
# ---------------------------------------------------------------------------

def _check_rate_limit(resp: requests.Response) -> None:
    remaining = int(resp.headers.get("X-RateLimit-Remaining", 999))
    if remaining < 5:
        reset_at = int(resp.headers.get("X-RateLimit-Reset", time.time() + 60))
        wait = max(1, reset_at - time.time()) + 2
        print(f"      [rate limit] {remaining} req left — sleeping {wait:.0f}s")
        time.sleep(wait)


def search_repos(
    language: str,
    star_lo: int,
    star_hi: int | None,
    max_pages: int = 10,
) -> list[dict]:
    """Fetch repos matching the query. max_pages caps API calls per bracket."""
    star_range = f"{star_lo}..{star_hi}" if star_hi else f">={star_lo}"
    q = (
        f"language:{language} "
        f"stars:{star_range} "
        f"forks:>={MIN_FORKS} "
        f"size:>={MIN_SIZE_KB} "
        f"fork:false archived:false "
        f"pushed:>{PUSHED_AFTER}"
    )
    results: list[dict] = []
    for page in range(1, max_pages + 1):
        resp = session.get(
            f"{BASE_URL}/search/repositories",
            params={
                "q":        q,
                "per_page": 100,
                "page":     page,
                "sort":     "stars",
                "order":    "desc",
            },
        )
        if resp.status_code in (422, 404):
            break
        resp.raise_for_status()
        _check_rate_limit(resp)
        items = resp.json().get("items", [])
        results.extend(items)
        if len(items) < 100:
            break
        time.sleep(2)   # Search API: 30 req/min secondary limit
    return results


# ---------------------------------------------------------------------------
# Filtering
# ---------------------------------------------------------------------------

def is_valid(repo: dict, seen: set[str]) -> bool:
    slug = repo["full_name"]
    if slug in seen or slug in KNOWN_MIRRORS:
        return False
    if not repo.get("has_issues", True):
        return False
    if repo.get("is_template", False):
        return False
    if repo.get("size", 0) < 50:       # KB — skip essentially empty repos
        return False
    return True


# ---------------------------------------------------------------------------
# Per-ecosystem sampling
# ---------------------------------------------------------------------------

def sample_ecosystem(
    language: str,
    target: int,
    seen: set[str],
    rng: random.Random,
) -> list[dict]:
    bracket_pools:   list[list[dict]] = []
    bracket_targets: list[int]        = []

    for lo, hi, weight in STAR_BRACKETS:
        # 3 pages = 300 candidates per bracket — enough to sample any allocation
        raw  = search_repos(language, lo, hi, max_pages=3)
        pool = []
        dedup: set[str] = set()
        for r in raw:
            if is_valid(r, seen) and r["full_name"] not in dedup:
                dedup.add(r["full_name"])
                pool.append(r)

        alloc = math.ceil(target * weight)
        bracket_pools.append(pool)
        bracket_targets.append(alloc)

        hi_str = str(hi) if hi else "∞"
        print(f"      stars {lo:>6}..{hi_str:<7}  raw={len(raw):>4}  valid={len(pool):>4}  alloc={alloc}")

    # Sample from each bracket; if a bracket is short, carry the deficit forward
    selected: list[dict] = []
    deficit = 0
    for i, (pool, alloc) in enumerate(zip(bracket_pools, bracket_targets)):
        want = alloc + deficit
        take = min(want, len(pool))
        chosen = rng.sample(pool, take)
        for r in chosen:
            seen.add(r["full_name"])
        selected.extend(chosen)
        deficit = want - take          # redistribute shortfall to next bracket

    return selected[:target]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    rng  = random.Random(SEED)
    seen: set[str]   = set()
    rows: list[dict] = []

    for eco_name, gh_lang, target in ECOSYSTEMS:
        print(f"\n{'='*55}")
        print(f"  {eco_name:<14} target={target}")
        chosen = sample_ecosystem(gh_lang, target, seen, rng)
        for r in chosen:
            rows.append({
                "slug":        r["full_name"],
                "ecosystem":   eco_name,
                "stars":       r["stargazers_count"],
                "language":    r.get("language") or gh_lang,
                "description": (r.get("description") or "")[:120],
            })
        print(f"  → selected {len(chosen)}/{target}")

    total = len(rows)
    print(f"\n{'='*55}")
    print(f"Total sampled: {total}")

    out = Path(__file__).parent / "candidate_repos.json"
    with open(out, "w") as f:
        json.dump({"seed": SEED, "count": total, "repos": rows}, f, indent=2)
    print(f"Metadata → {out}")

    # Ecosystem breakdown
    print("\nBreakdown:")
    for eco_name, _, target in ECOSYSTEMS:
        n = sum(1 for r in rows if r["ecosystem"] == eco_name)
        print(f"  {eco_name:<14} {n:>3}/{target}")

    # Ready-to-use slug list
    slugs = [r["slug"] for r in rows]
    print("\n# --- paste into scripts/repos_full.py ---")
    print(f"FULL_REPOS = {json.dumps(slugs, indent=4)}")


if __name__ == "__main__":
    main()
