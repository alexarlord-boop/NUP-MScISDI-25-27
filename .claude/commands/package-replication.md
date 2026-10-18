---
description: Build the replication package zip for paper submission or artifact evaluation
---

Build the replication package and report the result plainly — size, file count,
mode (anonymized or full).

1. `cd "Sem 3 Dissertation/dora-oss-dbt" && .venv/bin/python scripts/package_replication.py --out /tmp/replication_package.zip`
   (direct script call, not `mise run` — the mise Python toolchain is
   known-broken in this environment per the repo CLAUDE.md)
2. For the double-blind submission version, add `--anon`:
   `.venv/bin/python scripts/package_replication.py --anon --out /tmp/replication_package_anon.zip`
3. The package ships `data/` whole (the warehouse snapshot plus everything
   the notebook reads directly, e.g. `tags_raw.csv`) so the fast
   path — rebuild from the snapshot, no GitHub token, no network — actually
   works. This was confirmed by extracting a built package into a clean
   temp directory and running the fast path for real (not just assumed);
   don't narrow `INCLUDE_DIRS`/the data inclusion without re-testing the
   same way, since earlier versions of this script silently produced a
   package that crashed partway through reproduction (missing `analyses/`,
   missing `tags_raw.csv`, a wrong `nbconvert --output` path, missing
   `requirements.txt` entries, and a Python-version assumption that breaks
   on macOS's default `python3`) — every one of those was only caught by
   actually running the generated `REPRODUCE.md` instructions end to end.
4. If you change what the fast path needs (add a new notebook data
   dependency, a new required package, etc.), re-run the same clean-room
   test before trusting the package again: build it, extract to a scratch
   temp dir, `python3.13 -m venv .venv && pip install -r requirements.txt`,
   then follow `REPRODUCE.md`'s fast path literally, through
   `check_thesis.py claims` reporting all claims verified.
5. Archiving (Zenodo/Software Heritage/OSF, not GitHub alone) still needs a
   human action near submission time — not automated by this command.
