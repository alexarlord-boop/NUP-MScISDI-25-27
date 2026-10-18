---
description: Check the compiled paper-draft PDF for double-blind identity leaks
---

Run the double-blind anonymization gate and report the results plainly. This
checks the COMPILED PDF, not just the source — `paper-draft/main.tex` uses an
`\ifattributed`/`\else` toggle so the same source contains both the real and
anonymized author blocks; only the compiled output reflects what a reviewer
actually sees.

1. Rebuild first if `main.tex` changed since the last build:
   `cd "Sem 3 Dissertation/paper-draft" && latexmk -pdf -interaction=nonstopmode main.tex`
2. Run the gate (direct script call, not `mise run` — the mise Python
   toolchain is known-broken in this environment per the repo CLAUDE.md):
   `cd "../dora-oss-dbt" && .venv/bin/python scripts/check_anonymization.py`
3. The gate has two tiers:
   - **FAIL** (compiled PDF text or metadata): a real leak a reviewer would
     see. Must be zero before submission.
   - **WARN** (raw source scan): informational only, flags denylist hits
     anywhere in the source including the inactive `\else` branch — doesn't
     block the gate, worth a glance but not an error.
4. Before any real submission: confirm `\attributedfalse` is active (default)
   in `main.tex`'s preamble, not `\attributedtrue` — never submit the
   attributed build.
5. If a new self-identifying phrase needs to be checked for, add it to
   `DENYLIST` or `SOFT_PATTERNS` in
   `Sem 3 Dissertation/dora-oss-dbt/scripts/check_anonymization.py` rather
   than special-casing it ad hoc.
