#!/usr/bin/env python3
"""
D-37: backfill raw.repo_metadata.ecosystem for the 41 sample repos labelled
"Unknown" -- not a classification failure, a data-provenance gap.
repos_full.py's REPO_ECOSYSTEM dict was never extended past its original
300 entries when the sample grew to 341, so these 41 repos' ecosystem was
simply never assigned, despite all 41 having fully-populated, high-purity
(60-100%) primary_lang data already in the warehouse.

This is a one-time, idempotent backfill from existing warehouse data (no
GitHub API calls): sets ecosystem = primary_lang for every repo currently
labelled "Unknown" whose primary_lang is one of the six target ecosystems,
excluding the 4 external anchor-validation repos (which are legitimately
never assigned an ecosystem -- they're excluded from every ecosystem model
at the dbt staging layer regardless).

Usage:
    .venv/bin/python scripts/fix_ecosystem_unknown.py           # dry run
    .venv/bin/python scripts/fix_ecosystem_unknown.py --apply   # commit
"""
import sys
from pathlib import Path

import duckdb

DB_PATH = Path(__file__).parent.parent / "data" / "warehouse.duckdb"
ECOSYSTEMS = {"Go", "Java", "JavaScript", "Python", "Rust", "TypeScript"}
ANCHOR_REPOS = [
    "angular/angular",
    "kubernetes/kubernetes",
    "tensorflow/tensorflow",
    "microsoft/vscode",
]


def main() -> None:
    apply = "--apply" in sys.argv
    con = duckdb.connect(str(DB_PATH), read_only=not apply)

    anchors_sql = ",".join(f"'{r}'" for r in ANCHOR_REPOS)
    rows = con.execute(f"""
        select repo_slug, primary_lang, ecosystem
        from raw.repo_metadata
        where ecosystem = 'Unknown'
          and repo_slug not in ({anchors_sql})
    """).fetchall()

    print(f"{len(rows)} repos currently labelled Unknown (excluding anchors)")
    unmappable = [r for r in rows if r[1] not in ECOSYSTEMS]
    if unmappable:
        print(f"WARNING: {len(unmappable)} have a primary_lang outside the six "
              f"target ecosystems, left untouched: {unmappable}")
    mappable = [r for r in rows if r[1] in ECOSYSTEMS]
    print(f"{len(mappable)} mappable directly from primary_lang:")
    from collections import Counter
    print(" ", dict(Counter(r[1] for r in mappable)))

    if not apply:
        print("\nDry run only -- pass --apply to commit.")
        con.close()
        return

    con.execute("""
        update raw.repo_metadata
        set ecosystem = primary_lang
        where ecosystem = 'Unknown'
          and primary_lang in ('Go','Java','JavaScript','Python','Rust','TypeScript')
          and repo_slug not in ({})
    """.format(anchors_sql))
    con.execute("CHECKPOINT")
    n_after = con.execute("""
        select count(*) from raw.repo_metadata
        where ecosystem = 'Unknown' and repo_slug not in ({})
    """.format(anchors_sql)).fetchone()[0]
    print(f"Applied. Repos still Unknown (excluding anchors) after fix: {n_after}")
    con.close()


if __name__ == "__main__":
    main()
