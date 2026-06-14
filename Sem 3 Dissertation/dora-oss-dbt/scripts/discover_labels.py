#!/usr/bin/env python3
"""
Discover bug-related issue labels for each pilot repo.

Run before ingest.py to see which labels each repo actually uses,
so the ingestion fetches the right ones instead of guessing.

Usage:
    python scripts/discover_labels.py
"""
import os
import sys
import time
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")
sys.path.insert(0, str(Path(__file__).parent))
from repos import PILOT_REPOS

TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set.")

session = requests.Session()
session.headers.update({
    "Authorization": f"token {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
})

# Keywords that suggest a label tracks defects / regressions / failures
BUG_KEYWORDS = {
    "bug", "defect", "regression", "error", "crash",
    "failure", "broken", "fix", "incident", "fault",
}


def get_labels(owner: str, repo: str) -> list[dict]:
    results = []
    for page in range(1, 6):   # max 500 labels per repo is more than enough
        resp = session.get(
            f"https://api.github.com/repos/{owner}/{repo}/labels",
            params={"per_page": 100, "page": page},
        )
        if resp.status_code == 404:
            return results
        resp.raise_for_status()
        data = resp.json()
        if not data:
            break
        results.extend(data)
        if len(data) < 100:
            break
        remaining = int(resp.headers.get("X-RateLimit-Remaining", 999))
        if remaining < 10:
            reset = int(resp.headers.get("X-RateLimit-Reset", time.time() + 60))
            time.sleep(max(1, reset - time.time()) + 2)
    return results


def is_bug_related(name: str) -> bool:
    lower = name.lower()
    return any(kw in lower for kw in BUG_KEYWORDS)


def main():
    print(f"{'Repo':<35} {'Bug-related labels found'}")
    print("-" * 80)

    repo_labels: dict[str, list[str]] = {}

    for slug in PILOT_REPOS:
        owner, repo = slug.split("/")
        all_labels = get_labels(owner, repo)
        bug_labels = [l["name"] for l in all_labels if is_bug_related(l["name"])]
        repo_labels[slug] = bug_labels
        label_str = ", ".join(f'"{l}"' for l in bug_labels) if bug_labels else "(none found)"
        print(f"{slug:<35} {label_str}")

    # Emit a ready-to-paste Python constant
    print("\n\n# --- paste into ingest.py to replace _BUG_LABELS ---")
    print("# Maps each repo slug to its actual bug-related labels.")
    print("REPO_BUG_LABELS: dict[str, list[str]] = {")
    for slug, labels in repo_labels.items():
        if labels:
            label_list = ", ".join(f'"{l}"' for l in labels)
            print(f'    "{slug}": [{label_list}],')
        else:
            print(f'    "{slug}": [],  # no bug label found — MTTR will be null')
    print("}")


if __name__ == "__main__":
    main()
