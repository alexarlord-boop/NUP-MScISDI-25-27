> **Status check, 2026-11-28 (D-59).** This file accumulated three
> "superseded by X" layers below without the original Phase 0–7 checklists
> ever being swept for staleness. One of them was actively misleading: Phase
> 2 ("clustered SEs for the ITS panel", "harmonize multiplicity policy") read
> as still-TODO below, but both were done on 2026-10-08 (D-42) and the
> multiplicity/clustered-SE discipline was extended twice more since (D-56's
> slope significance work, D-57/D-58's figure fixes) — it is now the paper's
> headline finding, not an open item. Fixed inline below with D-NN pointers.
> Phase 0's last open bullet (propagate cuts to paper-draft) is marked
> superseded: the paper has since diverged into its own independently-edited,
> already-submitted document (D-44 onward), so "propagating" a 2026-10-06
> dissertation compression into it no longer makes sense. Phases 1, 3, 4, 6,
> 7 were checked against `docs/DECISIONS.md` and are genuinely still open
> (no D-NN entry closes them) — left as-is, they are dissertation-only
> backlog with no deadline pressure, not roadmap drift.

# 3-month roadmap (started 2026-10-06)

Defense was postponed; ~3 months of real runway now exist. This reframes
open items from "disclosed limitations to defend" into "things worth
actually fixing," and sequences them. Update checkboxes as phases close;
log the *why* of any substantive change in `DECISIONS.md` as usual (next
entry is D-40). This file is the plan; `DECISIONS.md` stays the record of
what actually happened and why.

Ordering logic: lowest-risk/highest-certainty first, new-research items
last, because each phase's output can change what the next phase is worth
doing. Phases 0–2 are prose/stats-only (no new data). Phases 3–6 touch the
pipeline and/or warehouse — check the DuckDB write lock and back up before
any of them, per repo hard constraints.

---

## Superseded by a paper deadline (2026-10-08)

**Venue decision: CauSE 2027 (ICSE workshop) primary, deadline 2026-11-13
(36 days from today) — EASE 2027 (deadline 2027-01-22) as fallback if CauSE
isn't reachable.** See `HARNESS_PLAN.md` for the full venue comparison
(MSR 2027 Technical Track's 17-day-out deadline was ruled out as
infeasible).

This reorders the phases below by merging them with `HARNESS_PLAN.md`'s
backlog. The logic: some items serve *both* the paper and the still-open
dissertation (same `claims.yaml`, same underlying estimate) — those move to
the front regardless of which document they were originally filed under.
Phase numbers below are unchanged for reference; execution order is now:

1. **Phase 2 (clustered SEs, multiplicity harmonization) + HARNESS_PLAN 4b
   (staggered-adoption/event-study check) + 4c (power/MDE statement) —
   do first, together.** ✅ DONE 2026-10-08 (D-42). Clustered SEs computed
   and reported alongside HC3 (larger on every dimension — serial
   correlation confirmed real — but no significance conclusion changes);
   Bonferroni applied to the main 4-outcome ITS test for the first time
   (α=0.0125, resolves the disclosed multiplicity inconsistency); a
   quarterly event-study specification (28 tests) finds 2 nominal hits
   (both MTTR, longer horizons), neither surviving its own Bonferroni
   correction — pooled null corroborated, not undermined; a formal MDE
   (0.110–0.338 SD) replaces the previously unprovenanced "d≈0.45–0.5"
   disclosure and is *more* favorable (smaller/more powerful), not less.
   Propagated to the dissertation (5 sites) and paper-draft (2 sites). See
   DECISIONS.md D-42 for the full writeup, including two real bugs caught
   and fixed along the way (an `OUTCOMES` namespace collision in the
   notebook, and a LaTeX macro name containing a digit that silently broke
   the entire preamble).
2. **HARNESS_PLAN 1 + 2 (number gate, citation gate bootstrap)** — ✅ DONE
   2026-10-08 (D-43). `scripts/check_paper_numbers.py` and
   `scripts/check_citations.py` built and wired into `mise.toml`
   (`paper-numbers`, `check-citations`, `check-citations-online`,
   `paper-done`) and two slash commands. `citations.yaml` bootstrapped for
   all 24 bibliography entries — all verified clean against live sources,
   zero fabricated/unlocatable/misattributed. Number gate run against the
   current pre-compression draft: 5 FAIL, 99 WARN, expected given Tier 3
   hasn't happened yet. Full detail: DECISIONS.md D-43,
   HARNESS_PLAN.md items 1-2.
3. **HARNESS_PLAN 3 (scope/compression, the actual paper draft)** — ✅ DONE
   2026-10-11 (D-44). Premise check first: `paper-draft/main.tex` turned out
   to already be a complete, well-written 5pp draft, and CauSE 2027's own
   limit is 8pp — so this was rightsizing with ~3pp of headroom, not an
   aggressive cut. Verified the exact ICSE 2027 format live
   (`\documentclass[10pt,conference]{IEEEtran}`, confirmed against the live
   Research Track page, not assumed) before touching anything; one real
   ambiguity (does CauSE's 8pp include references?) resolved conservatively
   and documented in the file header rather than guessed silently. Used the
   headroom to expand the one-sentence D-42 mention into two full
   paragraphs + a new double-column event-study figure — exactly what a
   causal-methods-specific audience wants to see, not what pure compression
   would have cut. Fixed the one genuine number-gate finding from a dry run
   (hand-typed `2,756` → `\ItsEligibleObsN`). Rebuilt clean: 6pp (within
   budget), 25/25 citations, dissertation side unaffected. Full detail:
   DECISIONS.md D-44.
4. **HARNESS_PLAN 6 + 7 + 5-fast-path (double-blind hygiene, AI disclosure,
   replication package fast path)** — ✅ DONE 2026-10-18 (D-45).
   `check_anonymization.py` checks the COMPILED PDF's actual text (not raw
   source, which can't tell an active `\ifattributed` branch from the
   inactive one) — verified both directions by deliberately testing a
   re-attributed build before trusting it. `main.tex` now compiles
   anonymized by default via an `\ifattributed` toggle. AI-disclosure
   section added. `package_replication.py` builds the replication zip —
   its first version had 5 separate bugs (missing `analyses/`, missing
   `data/tags_raw.csv`, a wrong `nbconvert` output path, missing
   `requirements.txt` packages, an unstated Python 3.10+ requirement), all
   only found by actually extracting the package into a clean `/tmp`
   directory and running the fast path for real — final clean-room test:
   58/58 claims verified with zero network access. Full detail:
   DECISIONS.md D-45.
5. **(originally deferred, later run anyway)** HARNESS_PLAN's full
   adversarial-reviewer simulation — ✅ DONE 2026-10-18 (D-46), run on
   explicit request ahead of this deferred slot. Produced
   `docs/REVIEW_SIM_2026-10-18.md`; its two most tractable findings
   (a Rosenbaum-paper citation mix-up, and an unprovenanced MDE framing)
   were fixed the same session. Its two MAJOR findings (no ITS comparison
   group; TWFE-vs-heterogeneity-robust estimator choice) fed directly into
   item 7 below.
6. **(originally deferred Phase 5, later run anyway)** CFR residual
   follow-up / matched-DiD — ✅ DONE 2026-10-18 (D-47), run on explicit
   request ("we want empirical results") rather than left as a paper
   future-work mention. Full detail in the Phase 5 section below and
   DECISIONS.md D-47.
7. **(originally deferred, later run anyway)** A Callaway-Sant'Anna
   heterogeneity-robust estimator (the natural next step after D-47's
   standard TWFE) — ✅ DONE 2026-10-19 (D-48), run on explicit request ("go
   on with [this]") rather than left as future-work. Implemented via the
   `differences` Python package (Dionisi, v0.3.0), same no-covariate panel
   as D-47. Corroborates the TWFE null on 3/4 dimensions (DF, LT, MTTR) and
   agrees with the TWFE (not the single-group ITS) on Lead Time's sign;
   surfaces one nominal, Bonferroni-fragile Change Failure Rate effect that
   joins rather than overturns the already-nominal CFR pattern seen
   elsewhere in this dissertation. Full detail: DECISIONS.md D-48.
8. **Still deferred, with reasons:**
   - Phase 1 (exposition additions) — dissertation-only, no deadline
     pressure.
   - Phase 3 + Phase 6 (ecosystem pipeline hardening + expansion) — not
     needed for either target.
   - **Phase 4 (ITS data refresh)** — explicitly not useful on this
     timeline: 36 days isn't enough additional calendar time to meaningfully
     grow the post-adoption-months panel. Revisit for the dissertation's
     eventual resubmission, not this paper.
   - Phase 7 (second examiner pass) — only relevant once the dissertation
     itself is being finalized, after the paper deadline passes.
   - A doubly-robust, covariate-adjusted extension of the D-48
     Callaway-Sant'Anna design, and an independent Sun-Abraham cross-check
     — narrower remaining future work now that the plain heterogeneity-robust
     estimator has been implemented and reported.

---

## Superseded again by supervisor feedback (2026-10-31)

Everything in the "Still deferred" list above (item 8) remains deferred —
nothing here changes that. What changes is that a new, higher-priority
input now exists: Dr. Kakoulli's first substantive review (two emails +
annotated PDFs, full detail in `docs/PROGRESS.md`'s 2026-10-31 entry and
the itemised external tracker `~/Desktop/Master Dissertation/1st Revision
31.10.2026.md`). **Official deadline is now known**: 15 January 2027
submission, January defence — this roadmap's original "~3 months of real
runway" framing (2026-10-06) undersold it; there is more room than that
framing assumed, so there's no reason to rush fixes at the expense of
getting them right.

Her own explicit priority order, which supersedes everything else in this
file until closed: **(1)** the CauSE 2027 paper's methodological points
(abstract panel/ITS-sample distinction, clustered-SE-as-primary
presentation, the "Pre-Registered" title/claim wording, three passages
marked in the annotated PDF, don't overclaim the null), **then (2)** the
corresponding corrections applied to the dissertation. One concrete bug
surfaced in her review that sits outside both lists and should just be
fixed outright: the dissertation's pre-registration citation says
`Petrunin (2025)` but the actual proposal is dated June 2026 (see
PROGRESS.md 2026-10-31 and the tracker doc's item 0).

- [ ] Work through the external tracker doc's numbered items in order
      (§1 CauSE paper, §2 dissertation, §3 replication/repo, §4 logistics).
- [ ] Keep the Kanban board (same Obsidian vault) in sync as items move;
      it exists specifically so progress is visible without re-reading
      this file or the tracker doc each time.
- [ ] The 300-vs-341-vs-eligibility-subset sensitivity re-run (tracker
      §2b) is the one item here with real new-analysis effort comparable
      to a past roadmap phase — scope it explicitly with her (full
      3-way re-run on all of RQ2-RQ4, or a narrower RQ4-only version)
      rather than assuming the larger scope silently.

Phase checklists below are kept as-is for reference; neither the ordering
above nor this new section replaces them — they're just not the current
priority until the supervisor-feedback items are closed.

---

## Phase 0 — Cut the duplication (do first, lowest risk) — ✅ DONE 2026-10-06

Confirmed by direct read (2026-10-06): §6.6 "Methodological Limitations"
(Discussion) and §7.2 "Research Limitations" (Conclusions) restate the same
points — observational design, proxy validity, statistical power, AI
detection coverage — in different words. Separately, §6.6 itself spends
~1,500–2,000 words narrating the D-30/D-37 bug-fix history ("found
2026-09-08, corrected 2026-09-10") for defects that are now fixed — that
history already lives in full in `DECISIONS.md`, so none of it is lost by
cutting it here.

- [x] §6.6: compressed each *already-fixed* defect (composite-score
      null-handling, DF denominator, AI-signal coverage gap, CFR
      label-matching, ecosystem-Unknown, RQ3 window mismatch) to one ~195-word
      paragraph. Decided against pointing only to `DECISIONS.md` (external to
      the submitted document) — moved the full original prose, near-verbatim,
      to a new Appendix F ("Pipeline Defect History", `\label{app:defects}`)
      instead, so nothing is deleted, only relocated. Kept the *standing*
      limitations in full (proxy validity, statistical power, the still-open
      CFR tie-block residual, serial correlation, temporal mismatch).
      Predictor-selection stability compressed similarly (caveat kept in
      place, forensic detail moved to the same appendix). See DECISIONS.md
      D-40.
- [x] §7.2: cut to a short summary paragraph + cross-reference to §6.6/
      Appendix F. Kept Sample-scope in full (genuinely unique: 38% researcher
      judgement, 41 post-cutoff repos, unrecoverable 300→341 history).
- [x] Checked Ch5 per-dimension OLS prose (§5.x, `sec:per_dim_ols`) against
      Appendix E — turned out not to be duplication (they're complementary:
      prose narrates headline coefficients, appendix tabulates the full
      significant/marginal set), but the comparison surfaced a real
      stale-data defect instead: Appendix E's DF/LT coefficient tables were
      hand-typed and never refreshed after D-37, with one row (Lead Time's
      `release_regularity`) asserting a marginal significance ($p$≈0.05) the
      current data flatly contradicts ($p$=0.321). Fixed both tables against
      `dimension_coefficients.csv`. See DECISIONS.md D-41.
- [x] Re-measure body word count: 19,917 → 18,667 words (`detex`, same method
      as D-38 for comparability — `texcount` still won't run on an extracted
      snippet, a tooling quirk, not re-solved this round). Smaller reduction
      than the ~2,000–2,500 estimated; overshoot against 13,000–15,000 (B8)
      is reduced, not closed. The unchecked Ch5/Appendix E pass above is the
      next-best lever if more is needed.
- [x] Rebuilt (80pp, unchanged — content relocated to an appendix, not cut,
      so total length didn't drop) + `check_thesis.py all` (49/49 green).
- [x] ~~Propagate to `paper-draft/main.tex` if it mirrors the cut sections~~ —
      **superseded, 2026-11-28.** The paper has since become its own
      independently-edited, already-submitted document (D-44 onward, now at
      D-58) with its own compression/scope decisions; this 2026-10-06 cut
      no longer has anything to "propagate" into.

Target was recovering most or all of the ~5,000–7,000 word overshoot without
removing a single finding, table, or number — partially met (1,250 of
5,000–7,000). Content-preservation goal fully met (appendix, not deletion).

## Phase 1 — Exposition (from the plain-English read)

- [ ] Add a short framing paragraph (end of Ch1 or start of Ch3) previewing
      "why four designs of increasing rigor, and why they might disagree" —
      currently this logic only appears retrospectively in Ch6/Ch7.
- [ ] Add a practitioner-implications paragraph to Ch7 (closes N4: currently
      1 citation in 145 lines, no real-world takeaway). Core line: cross-
      sectional adopter-vs-non-adopter comparisons aren't a reliable way to
      know if AI tooling is helping *your* team — you need your own
      before/after data.
- [ ] Revisit N9 (Greek abstract missing the pre-registration-deviation
      disclosure the English one has) once Phase 0's word budget is settled.
- [ ] N10 (abstracts aren't full 1:1 translations) — lower priority, only if
      time remains.

## Phase 2 — Cheap rigor upgrades (from the hard-Q&A read) — ✅ DONE 2026-10-08 (D-42), extended since

- [x] Clustered standard errors for the ITS panel (cluster by `repo_id`,
      compare to current HC3, report both). **Done (D-42)**: clustered SEs
      computed and reported alongside HC3 (larger on every dimension —
      serial correlation confirmed real). Became load-bearing, not just
      disclosure: D-56 discovered the slope coefficient's own significance
      had never been checked at all, and under the clustered (primary) spec
      it is significant for Change Failure Rate (p=0.0001) — now the paper's
      headline finding, not an open gap.
- [x] Harmonize multiplicity policy: cross-sectional battery uses
      Bonferroni, ITS doesn't. **Done (D-42)**: Bonferroni applied to the
      main 4-outcome ITS test (α=0.0125). **Extended (D-56)**: an 8-test
      threshold (α=0.00625, covering level + slope x 4 outcomes) applied once
      the slope estimates were registered — CFR's slope survives it.

## Phase 3 — Pipeline hardening (prerequisite for Phase 6)

Confirmed by direct read (2026-10-06): `ecosystem` is written once into
`raw.repo_metadata` at ingest time from `eco_map.get(slug) or
DEFAULT_ECO_MAP.get(slug, "Unknown")` — and `DEFAULT_ECO_MAP` is only
populated for repos that went through the *original* automated
`sample_repos.py` flow. Any repo added outside that flow (the 90
hand-curated supplements, the 5 canonical additions, anything future) has
no guaranteed entry and silently defaults to `"Unknown"` — the exact
failure mode that caused D-37's 41-repo Ecosystem-Unknown defect. Nothing
downstream re-derives or validates it. Adding a new ecosystem today would
hit this a fourth time.

The fix is small and already has the raw material: `raw.repo_metadata`
already carries `primary_lang` (and `lang_pct_json`) for every ingested
repo, fetched from the GitHub API — confirmed present in
`stg_repo_metadata.sql`. This is literally what `fix_ecosystem_unknown.py`
used to backfill the 41 repos last time, just not wired in as the default.

- [ ] Derive `ecosystem` from `raw.repo_metadata.primary_lang` automatically
      instead of the hand-maintained `eco_map`/`DEFAULT_ECO_MAP` dict.
- [ ] Add a dbt test asserting `ecosystem` is never null / never `'Unknown'`
      across the sample — fail the build instead of silently degrading.
- [ ] Regression-check: confirm the new derivation reproduces current
      ecosystem labels for all 341 existing repos before trusting it for new
      ones.

Worth doing regardless of whether Phase 6 happens — it closes a bug class
that has already cost one full recompute round (D-37).

## Phase 4 — Data refresh for ITS power

Already flagged as D-16 ("deferred to 4–6 weeks pre-submission"). With real
runway, this is the single best lever on the most-asked defense question
(is the null just underpowered).

- [ ] Re-run ingest closer to the actual submission date so more AI-adopting
      repos cross the 12-month post-adoption threshold, pushing ITS-eligible
      N from 49 toward the ~90 needed for d=0.3 power.
- [ ] Full recompute; report the result honestly either way — this is a real
      test, not a fishing trip for significance.

## Phase 5 — CFR residual follow-up (new research, highest payoff) — ✅ DONE 2026-10-18 (D-47)

Ch7 §7.3 proposed this as future work: a matched difference-in-differences
estimator (combine the existing PSM matching with within-repo trend control)
to test whether the one nominal, test-dependent CFR signal that survives
matching is real or an artefact of which paired test is applied. Also
addresses MAJOR-1/MAJOR-2 from the 2026-10-18 adversarial review simulation
(docs/REVIEW_SIM_2026-10-18.md): the single-group ITS has no comparison
group.

- [x] Implement and run it. The pair-synchronized version (assign each
      PSM-matched control its treated partner's pseudo-adoption date) was
      tried first and found empirically infeasible — only 1/57 matched
      pairs (2/57 loosened) have both members meeting the eligibility bar,
      since PSM's matching pool and the ITS's eligibility criterion barely
      overlap. Pivoted to a pooled two-way fixed-effects DiD on the full
      341-repo panel (161 never-treated controls) instead.
- [x] Report the result in Ch7 regardless of outcome — turns an open
      question into an actual finding either way. Result: null on all four
      DORA dimensions, and the Lead Time/CFR point estimates reverse sign
      relative to the single-group ITS — corroborates the null, undermines
      any directional reading of either design's point estimates. Written
      into dissertation.tex (Methodology, Results/RQ4, H5 Adjudication,
      Discussion/Limitations, Conclusions §7.2/§7.3, both Abstracts) and
      propagated to paper-draft/main.tex (Abstract, Method, new Results
      §IV-D, Discussion, Threats, Conclusion). See DECISIONS.md D-47.

## Phase 6 — Ecosystem expansion (stretch, only after Phase 3)

`sample_repos.py`'s stratified search is genuinely reusable — `ECOSYSTEMS`
and `STAR_BRACKETS` are plain config lists, and GitHub's search API supports
language filters for PHP/C++/Ruby natively. But the *sample itself* was
never purely automated: `repos_full.py`'s own docstring says 90 of the
original 300 were hand-curated replacements for noise (tutorials, malware,
research-paper code), done by manual inspection via one-off patch scripts —
there's no tool to redo that step; it's real research labor each time, not
pipeline debt.

- [ ] Do not start before Phase 3 lands (same bug otherwise).
- [ ] Pick one new ecosystem (PHP or Ruby look like the best GitHub-search
      fit) rather than all three excluded ones, given remaining time.
- [ ] Budget real hours for manual noise-filtering of the candidate list —
      this is the part that doesn't automate.
- [ ] Full re-ingest/dbt/detect/recompute; report whether central findings
      hold, change, or are unaffected by the added ecosystem.

## Phase 7 — Final verification pass

- [ ] Second independent examiner pass for Ch3–Ch6 (pending since D-37's
      rewrite — still ungraded as of D-38/D-39, see PROGRESS.md quality
      board).
- [ ] Final word-count and both-abstract re-check.
- [ ] `check_thesis.py all` + full rebuild + close out `DECISIONS.md` /
      `PROGRESS.md` for submission.

---

**Dependencies:** Phase 6 requires Phase 3. Phases 4 and 5 touch the same
warehouse/pipeline machinery and are easiest done back-to-back. Phases 0–2
have no dependency on 3–6 and can run in parallel with them if useful.
