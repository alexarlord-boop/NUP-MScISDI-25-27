---
description: Check paper-draft/main.tex for hand-typed numbers that should be claims.yaml macros
---

Run the paper's number gate and report the results plainly — don't editorialize,
don't start fixing things unless explicitly asked to.

1. `cd "Sem 3 Dissertation/dora-oss-dbt" && .venv/bin/python scripts/check_paper_numbers.py`
   (do not use `mise run` for this — the mise Python toolchain is known-broken in
   this environment per the repo CLAUDE.md; call the script directly)
2. Summarize: how many FAIL (exact match to a tracked claim.yaml value — verify by
   hand, these are false-positive-prone for short/round numbers per the script's
   own note) vs WARN (unregistered number, lower confidence).
3. If asked to fix findings: for each real match, replace the bare number in
   `paper-draft/main.tex` with the corresponding `\Macro` from `claims.tex`
   (check `claims.yaml` for the macro name), never hand-edit the number itself.
   A bare number that isn't actually a tracked statistic (a hyperparameter, a
   citation year, a table column count) should be suppressed in place with a
   trailing `% ORPHAN-OK: <reason>` comment, not silently ignored.
4. Rebuild `paper-draft` after any fix and re-run the gate to confirm it's clean.
