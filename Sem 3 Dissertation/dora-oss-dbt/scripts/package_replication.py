#!/usr/bin/env python3
"""Replication package builder. Assembles everything needed to reproduce this
paper's analysis into a single zip: pipeline code, a frozen warehouse
snapshot, the provenance registries, and a generated REPRODUCE.md with exact,
tested commands.

Usage: package_replication.py [--anon] [--out PATH]

  --anon  Strip author-identifying strings from included text files (same
          denylist as check_anonymization.py) for the double-blind
          submission period. Binary files (the .duckdb snapshot) are
          included as-is since they carry no author-identifying text.
  --out   Output zip path (default: ../replication_package.zip)

Fast path only: this ships the existing data/warehouse.duckdb snapshot so a
reviewer can reproduce every number WITHOUT a GITHUB_TOKEN or the hours of
wall-clock time a full re-ingest of 341 repositories takes. The full
from-scratch path (mise run pipeline) is documented in the generated
REPRODUCE.md but not exercised by this script -- see HARNESS_PLAN.md item 5
for why that split is the right scope for an AE reviewer.
"""
import re
import shutil
import sys
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DEFAULT = ROOT.parent / "replication_package.zip"

# Paths relative to ROOT (dora-oss-dbt/) to include verbatim. "analyses"
# carries both the notebook source (needed to re-run the fast path at all)
# and its already-generated CSVs/PNGs (so a reviewer can verify claims.yaml
# immediately without re-executing anything first) -- confirmed necessary
# by actually extracting and testing an early build of this package, which
# failed without it (no notebook present to run).
INCLUDE_DIRS = ["scripts", "models", "analyses"]
INCLUDE_FILES = [
    "requirements.txt", "mise.toml", "dbt_project.yml", "profiles.yml",
    ".env.example", "claims.yaml",
]
# The whole data/ dir, not just warehouse.duckdb: the notebook reads
# data/tags_raw.csv directly (the DF tag-based sensitivity check) -- found
# by actually extracting and running the fast path end-to-end, which failed
# with FileNotFoundError until this was included. Only 41MB total; cherry-
# picking individual files risks missing the next one a future notebook
# edit adds, so include the directory wholesale instead.
INCLUDE_DATA_DIR = "data"
CITATIONS_FILE = "citations.yaml"

EXCLUDE_SUFFIXES = {".pyc"}
EXCLUDE_DIR_NAMES = {"__pycache__", "target", "dbt_packages", "logs"}

# Same denylist as check_anonymization.py -- kept in sync manually since
# these are two small, independent scripts; if this drifts, check_anonymization.py's
# denylist is the authoritative one to update first.
ANON_DENYLIST = ["Aleksandr Petrunin", "Petrunin", "Neapolis University", "NUP Pafos"]

REPRODUCE_MD_TEMPLATE = """# Reproducing this paper's results

Generated {date} by `scripts/package_replication.py`. Two paths:

## Fast path (recommended for review) -- minutes, no GitHub token needed

This package ships `data/warehouse.duckdb`, a frozen snapshot of the raw
GitHub data already ingested for all {n_repos_note} sample repositories.
Rebuilding the analysis from this snapshot does not touch the network.

**Requires Python 3.10 or later** (the codebase uses PEP 604 type-hint
syntax, e.g. `dict | None`). On macOS, plain `python3` commonly resolves to
the older system Python (3.9) -- check `python3 --version` first, or use an
explicit `python3.1x` / `python3.13` if available.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python --version   # confirm this says 3.10+ before continuing
.venv/bin/dbt run                              # rebuild all marts from the snapshot
.venv/bin/jupyter nbconvert --to notebook --execute \\
  --ExecutePreprocessor.timeout=1800 \\
  --output dora_explorer_executed.ipynb analyses/dora_explorer.ipynb
.venv/bin/python scripts/gen_claims.py          # regenerate claims.tex from claims.yaml
.venv/bin/python scripts/check_thesis.py claims # verify every number against its source CSV
```

Expected result: `check_thesis.py claims` reports every registered claim
verified against the regenerated `analyses/*.csv` files, confirming every
number in the paper traces back to this snapshot.

## Full path (from an empty warehouse) -- hours, needs a GitHub token

Only needed to re-ingest from live GitHub data (e.g. to extend the panel
with more recent months). Requires a `GITHUB_TOKEN` (copy `.env.example` to
`.env` and fill it in) and is subject to GitHub API rate limits across
{n_repos_note} repositories x multiple event types -- budget real wall-clock
time, not a quick run.

```bash
cp .env.example .env   # fill in GITHUB_TOKEN
rm data/warehouse.duckdb   # start from empty -- only if you intend a full re-ingest
.venv/bin/python scripts/ingest.py
.venv/bin/python scripts/classify_tracker.py
.venv/bin/dbt run
.venv/bin/python scripts/detect_ai_signals.py
# then the fast-path notebook/claims steps above
```

## Provenance registries

- `claims.yaml` -- every headline number in the paper, with its source
  script/CSV and (for most entries) a machine-checkable rule verified by
  `check_thesis.py claims`.
- `citations.yaml` -- every bibliography entry, with a verified DOI/arXiv
  ID/URL and how it was checked. Verify offline with
  `check_citations.py`, or re-confirm liveness with
  `check_citations.py --online`.

## What's NOT in this package

`.env` (secrets), `.venv/` (reinstall from `requirements.txt`), and
anything else excluded by `.gitignore`. The dissertation and paper LaTeX
sources are not included here -- this package is the data pipeline and
provenance registries only.
"""


def should_skip(path: Path) -> bool:
    if path.suffix in EXCLUDE_SUFFIXES:
        return True
    return any(part in EXCLUDE_DIR_NAMES for part in path.parts)


def anonymize_text(text: str) -> str:
    for needle in ANON_DENYLIST:
        text = re.sub(re.escape(needle), "[REDACTED]", text, flags=re.IGNORECASE)
    return text


def build(out_path: Path, anon: bool) -> None:
    n_members = 0
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for dirname in INCLUDE_DIRS:
            base = ROOT / dirname
            if not base.exists():
                continue
            for p in base.rglob("*"):
                if p.is_dir() or should_skip(p):
                    continue
                arcname = f"dora-oss-dbt/{p.relative_to(ROOT)}"
                if anon and p.suffix in {".py", ".sql", ".md", ".yaml", ".yml", ".toml", ".txt", ".ipynb"}:
                    content = anonymize_text(p.read_text(errors="replace"))
                    zf.writestr(arcname, content)
                else:
                    zf.write(p, arcname)
                n_members += 1

        for rel in INCLUDE_FILES:
            p = ROOT / rel
            if not p.exists():
                print(f"warn: {rel} not found, skipping", file=sys.stderr)
                continue
            arcname = f"dora-oss-dbt/{rel}"
            if anon and p.suffix in {".py", ".sql", ".md", ".yaml", ".yml", ".toml", ".txt", ".ipynb"}:
                zf.writestr(arcname, anonymize_text(p.read_text(errors="replace")))
            else:
                zf.write(p, arcname)
            n_members += 1

        citations_path = ROOT / CITATIONS_FILE
        if citations_path.exists():
            content = citations_path.read_text()
            if anon:
                content = anonymize_text(content)
            zf.writestr(f"dora-oss-dbt/{CITATIONS_FILE}", content)
            n_members += 1

        data_dir = ROOT / INCLUDE_DATA_DIR
        warehouse = data_dir / "warehouse.duckdb"
        if not warehouse.exists():
            print(f"FAIL: {warehouse} not found -- fast path will not work "
                  f"without the warehouse snapshot", file=sys.stderr)
            sys.exit(1)
        for p in data_dir.rglob("*"):
            if p.is_dir() or should_skip(p):
                continue
            zf.write(p, f"dora-oss-dbt/{p.relative_to(ROOT)}")
            n_members += 1

        reproduce = REPRODUCE_MD_TEMPLATE.format(
            date=date.today().isoformat(), n_repos_note="341"
        )
        zf.writestr("REPRODUCE.md", reproduce)
        n_members += 1

    size_mb = out_path.stat().st_size / 1_000_000
    print(f"Wrote {out_path} ({size_mb:.1f} MB, {n_members} files)")
    print(f"Mode: {'anonymized' if anon else 'full (attributed)'}")


def main() -> int:
    args = sys.argv[1:]
    anon = "--anon" in args
    args = [a for a in args if a != "--anon"]
    out_path = OUT_DEFAULT
    if args and args[0] == "--out":
        out_path = Path(args[1])
    elif args:
        print(__doc__)
        return 2
    build(out_path, anon)
    return 0


if __name__ == "__main__":
    sys.exit(main())
