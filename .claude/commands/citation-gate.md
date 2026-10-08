---
description: Verify every paper-draft bibliography entry against citations.yaml (offline + optional online liveness)
---

Run the paper's citation gate and report the results plainly. This gate exists
because this exact project already had one fabricated bibliography entry and two
unlocatable references slip past human review once (see
`Sem 3 Dissertation/docs/PROGRESS.md`, 2026-08-09 examiner session) — treat any
FAIL as a real integrity concern, not a formality.

1. Offline check (always safe to run, no network dependency beyond reading the
   local registry):
   `cd "Sem 3 Dissertation/dora-oss-dbt" && .venv/bin/python scripts/check_citations.py`
   (direct script call, not `mise run` — the mise Python toolchain is
   known-broken in this environment per the repo CLAUDE.md)
2. Online liveness check (only when asked, or before an actual submission push —
   it hits Crossref/arXiv/publisher URLs over the network):
   `.venv/bin/python scripts/check_citations.py --online`
3. If a `\bibitem` has no `citations.yaml` entry, or an entry isn't
   `status: verified`: **do not mark it verified from memory.** Use WebSearch/
   WebFetch to find a live, authoritative source (Crossref, arXiv, publisher
   page, or the organization's own site) confirming the title, authors, venue,
   and year match, then add/update the `citations.yaml` entry with a real DOI,
   arXiv ID, or URL, `verified_on` (today's date), and `verified_via` naming
   what was actually checked. If nothing confirms it, mark `status: unverifiable`
   and say so plainly — don't guess.
4. A new `\bibitem` added to `paper-draft/main.tex` always needs a matching
   `citations.yaml` entry in the same change — never let the two drift.
5. `citation-gate.py --online`'s known false positive: `gitclear2024` returns
   HTTP 403 (confirmed bot-wall, not a dead link — see its `notes` field in
   citations.yaml). Don't "fix" this by replacing the URL.
