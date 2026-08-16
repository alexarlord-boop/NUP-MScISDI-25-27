#!/usr/bin/env python3
"""Fetch git tags (with dates) for all sample repos via GitHub GraphQL.

Purpose: tag-based Deployment Frequency sensitivity (construct-validity threat:
projects that tag but do not create GitHub Release objects are invisible to the
Releases-based DF proxy — e.g. microsoft/vscode).

Output: data/tags_raw.csv  (repo_slug, tag_name, tag_date)
Writes CSV, not DuckDB, to avoid write-lock contention; loaded by the
df_tags_sensitivity analysis and folded into the warehouse at the next refresh.

Resumable: repos already present in the CSV are skipped on re-run.
"""
import csv
import os
import sys
import time
from pathlib import Path

import duckdb
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set")

GQL = "https://api.github.com/graphql"
HEADERS = {"Authorization": f"bearer {TOKEN}"}

QUERY = """
query($owner: String!, $name: String!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    refs(refPrefix: "refs/tags/", first: 100, after: $cursor,
         orderBy: {field: TAG_COMMIT_DATE, direction: DESC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        name
        target {
          __typename
          ... on Commit { committedDate }
          ... on Tag { target { ... on Commit { committedDate } } }
        }
      }
    }
  }
  rateLimit { remaining resetAt }
}
"""


def fetch_repo_tags(owner: str, name: str):
    tags, cursor = [], None
    while True:
        payload = None
        for attempt in range(5):
            try:
                r = requests.post(GQL, json={"query": QUERY, "variables":
                                  {"owner": owner, "name": name, "cursor": cursor}},
                                  headers=HEADERS, timeout=60)
                if r.status_code == 200:
                    body = r.json()
                    if "data" in body:
                        payload = body
                        break
            except (requests.exceptions.RequestException, ValueError) as e:
                print(f"  retry {attempt+1}/5 {owner}/{name}: {e}", flush=True)
            time.sleep(10 * (attempt + 1))
        if payload is None:
            print(f"  GIVING UP on {owner}/{name}", flush=True)
            return tags
        data = payload["data"]
        repo = data.get("repository")
        if repo is None:          # renamed/deleted repo
            return tags
        refs = repo["refs"]
        for node in refs["nodes"]:
            t = node["target"] or {}
            date = t.get("committedDate") or (t.get("target") or {}).get("committedDate")
            if date:
                tags.append((node["name"], date))
        if data["rateLimit"]["remaining"] < 100:
            print("  rate limit low — sleeping 60s", flush=True)
            time.sleep(60)
        if not refs["pageInfo"]["hasNextPage"]:
            return tags
        cursor = refs["pageInfo"]["endCursor"]


def main():
    conn = duckdb.connect(str(ROOT / "data" / "warehouse.duckdb"), read_only=True)
    slugs = [r[0] for r in conn.execute(
        "SELECT DISTINCT repo_slug FROM raw.repo_metadata ORDER BY 1").fetchall()]
    conn.close()

    out_path = ROOT / "data" / "tags_raw.csv"
    done = set()
    if out_path.exists():
        with open(out_path, newline="") as f:
            done = {row["repo_slug"] for row in csv.DictReader(f)}
    mode = "a" if out_path.exists() else "w"
    with open(out_path, mode, newline="") as f:
        w = csv.writer(f)
        if mode == "w":
            w.writerow(["repo_slug", "tag_name", "tag_date"])
        todo = [s for s in slugs if s not in done]
        print(f"{len(slugs)} repos total, {len(todo)} to fetch", flush=True)
        for i, slug in enumerate(todo, 1):
            owner, name = slug.split("/", 1)
            tags = fetch_repo_tags(owner, name)
            for tag_name, date in tags:
                w.writerow([slug, tag_name, date])
            f.flush()
            print(f"[{i}/{len(todo)}] {slug}: {len(tags)} tags", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
