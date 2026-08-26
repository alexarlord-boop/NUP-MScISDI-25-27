# Methodological Decision Log

Why things are the way they are. Each entry = one defensible decision. This doubles as
the viva preparation sheet: every entry is an anticipated examiner question.
Add new entries at the bottom with the next D-number and the date.

Format: **Decision** — Rationale — Alternatives rejected — Where in the text.

---

**D-01 · DORA proxies from public GitHub artefacts** (2025)
DF = GitHub Releases/month; LT = PR open→merge cycle time; CFR = hotfix-PR rate;
MTTR = bug-issue time-to-close. Rationale: only public, uniformly available signals
across 341 repos; no self-report bias. Rejected: survey-based DORA (self-selection),
deployment-API data (not public). Text: §3.5. Known cost: DF is blind to non-Release
deploy models (microsoft/vscode anchor case, §5 Anchor Validation) — this became RQ5.

**D-02 · Primary window Jan 2023 – Dec 2024** (2025)
24 months balances recency vs. seasonal coverage; predates the mass AI-adoption
inflection (86% of adopters post-window), which motivated D-08. Text: §3.4.

**D-03 · Six language ecosystems, ~341 repos** (2025)
Go/Java/JavaScript/Python/Rust/TypeScript — spans compiled/interpreted, old/young
communities. Sampling by stars + activity floors. Text: §3.4.

**D-04 · Composite score = mean of four percentile ranks; tiers = quartiles (ntile-4)**
GMM showed no natural discontinuities (Silhouette 0.211), so tiers are rank-defined,
not claimed as natural kinds — stated explicitly in H3 adjudication. Text: §5 RQ2.

**D-05 · GMM k selected by Silhouette, not BIC** (2025)
BIC monotone-decreasing k=2–4 (no elbow) → uninformative; Silhouette decisive at k=2.
Text: §5 RQ2, Table gmm.

**D-06 · LASSO (5-fold CV) before ordinal logistic; RF as robustness** (2025)
18 candidate predictors, n=341 → regularisation guards overfitting; RF permutation
importance as nonparametric cross-check. Text: §5 RQ3.

**D-07 · AI detection = 33 observable channels, two confidence tiers** (2025-11)
Detects artefact traces (config files, reviewer bots, co-author trailers), NOT
self-reported usage; ground-truthed on a manual sample (82% precision). The gap to
self-reported adoption (62% current use, Stack Overflow Developer Survey 2024 — the
previously cited "Octoverse 73%" figure was a misattribution, corrected 2026-08-11)
is a finding about observability, not an error.
Tier-1 (high-confidence) used for sensitivity analysis. Text: §5 RQ4.

**D-08 · ITS window extended to Jan 2021 – Jun 2026** (2026-05)
Because 86% of adopters adopted after the primary window (D-02), the ITS panel uses an
extended ingest so that ≥12-month post-adoption series exist. Text: §5 ITS.

**D-09 · ITS eligibility: ≥12 months pre AND post; proceed only if N>30** (pre-registered)
Pre-registered before running; N=35 cleared the bar. Sensitivity: ≥6-month threshold
(n=43) checked for direction stability. Rejected: ad-hoc thresholds chosen after
seeing results (would invalidate inference). Text: §5 ITS, §27b robustness.

**D-10 · Segmented regression w/ repo fixed effects + HC3 errors; placebo permutations (N=500)**
Placebo test empirically validates that the design would detect real effects — the
defence against "your null is just low power". Text: §5 ITS Robustness.

**D-11 · PSM on 8 observables, 0.41 SD caliper → 63 pairs** (2026)
Caliper chosen for covariate balance (all post-match |SMD|<0.11). Accepted cost:
common-support loss (89 unmatched large adopters) — inference scoped accordingly.
Text: §5 PSM.

**D-12 · Bonferroni correction within the MWU family (α=0.010)** (2026)
Five outcomes tested; only CFR survives correction. Text: §5 Cross-Sectional.

**D-13 · H5 verdict phrased as "cautionary null", not "AI has no effect"** (2026-06)
The study cannot confirm the null with high power; it reports absence of evidence for
vendor claims within the observation window. Text: §5 H5 Adjudication, §6.

**D-14 · Results provenance registry + LaTeX macros** (2026-08-09)
Every headline number lives in `dora-oss-dbt/claims.yaml` → generated `claims.tex`
macros → used in prose. Guards against text/analysis drift (the +72h→+47.5h LT
revision when the ITS sample grew from N=21 to N=35 is the motivating example).
Enforced by `mise run thesis-claims`.

**D-15 · babel [greek,english]; Greek abstract keeps literal comma-decimal numbers**
Last babel option = main language. Latin terms inside the Περίληψη need
`\textlatin{}`. Claims macros are English-format only. (2026-08-09 front-matter
incident — see commit a7e8a6a.)

**D-16 · Final data refresh deferred to 4–6 weeks pre-submission** (planned, tracked
as Task #4 in the session task list; NOT YET EXECUTED as of 2026-08-16)
Warehouse currently runs through 2026-06-30. Extending the ingest window buys ITS
eligibility for more repositories precisely because 86% of adopters adopted after the
primary 2023–24 window (D-08) — each added month of panel moves the "≥12 months
post-adoption" cutoff through the highest-adoption period. Re-ingesting today nets
only one complete month; deferring maximizes the payoff per re-run. Rationale for
NOT running continuously: (1) the eligibility rule is pre-registered and mechanical,
so extending the *administrative censoring date* is legitimate — standard practice
in longitudinal studies — but re-running the full pipeline repeatedly invites
uncontrolled researcher-degrees-of-freedom if done reactively; (2) the marginal ITS
Lead Time result (p=0.066, D-13) may cross 0.05 in either direction on refresh —
report both the original N=35 estimate and the refreshed one as a transparency
measure, not as post-hoc cherry-picking. Also folds in PR-title ingestion (currently
absent from `raw.pull_requests`, see D-17 blocker note) to enable a revert-rate CFR
sensitivity proxy independent of hotfix-label discipline.

**D-17 · Rosenbaum sensitivity bounds added to PSM (2026-08-16)**
"Unmeasured confounding survives PSM" was an unquantified caveat in both documents.
`scripts/psm_sensitivity.py` independently re-fits the propensity model (reproducing
the published 63/152 matched pairs exactly — an end-to-end reproducibility check)
and computes Rosenbaum Γ* per outcome: the smallest hidden-bias odds ratio that would
flip the matched null to significant in a given direction. Findings, both now cited
in dissertation §5.6.1 and the paper's threats-to-validity paragraph: DF's "AI
better" direction is fragile (Γ*=1.05 — near-zero bias would tip it); CFR's "AI
worse" direction is the fragile one there (Γ*=1.2), consistent with CFR being the
one dimension significant pre-matching (sharpens, not undermines, the selection-
artefact interpretation); Lead Time and composite are the sturdiest matched nulls
(Γ*≥1.6 either direction). Caught during implementation: the rank-polarity check
(all four DORA ranks are "higher=better", verified against raw metrics) revealed the
first-draft script had `gamma_star_better`/`gamma_star_worse` column labels
literally swapped — fixed and re-verified before any document referenced the CSV.
Data: `analyses/psm_sensitivity.csv`; claims: psm_gamma_df_better, psm_gamma_cfr_worse.

**D-18 · Primary-window methodology fix + full RQ1-RQ4 recompute (2026-08-19/26)**

*Discovery.* While building tag-based DF sensitivity (in progress, PROGRESS.md open
item 6), a live query showed
`mart_dora_proxies.total_releases` summed to EXACTLY the current unfiltered
`raw.releases` count (20,663 = 20,663), though only 10,319 (50%) fall inside the
dissertation's stated primary window (Jan 2023–Dec 2024, §3.4). `int_release_cadence`,
`int_pr_lifecycle`, and `stg_issues` had never had a date filter — the primary-window
claim covering N=341's RQ1–RQ4 headline results (composite score, GMM, LASSO,
cross-sectional MWU, PSM) was not actually what was computed. Impact was quantified
before fixing (Spearman rank corr 0.898 unfiltered-vs-windowed DF — real reshuffling,
not negligible) and the user chose "fix now, full recompute" over deferring to D-16.

*Root cause 1 — missing window filter.* Fixed by adding `primary_window_start`/`_end`
dbt vars (`dbt_project.yml`) and filtering ONLY `mart_dora_proxies`'s own three
aggregation CTEs (`pr_metrics`, `release_metrics`, `issue_metrics`); the shared
intermediate models stay unfiltered so `mart_its_dataset`'s deliberately extended
window (D-08) is untouched. Verified: post-fix, `mart_dora_proxies.total_releases`
sum = 10,319, matching the live windowed count exactly; N stayed 341 (the `all_repos`
CTE, which determines sample membership, was deliberately left unfiltered too, so
repos with zero in-window activity get `coalesce(...,0)` rather than being dropped).

*Root cause 2 — ingestion pagination cap.* `MAX_PAGES=20` in `ingest.py` (used only by
`fetch_releases`, which has no server-side date filter and receives releases
newest-first) silently truncated release history for `googleapis/google-cloud-python`
— its entire 2023–2024 history was never fetched, only Feb 2025–Jun 2026 (1,970
releases, hitting the 2,000-release cap). Confirmed isolated to this one repo (out of
341) via a full-sample query. Fixed: `MAX_PAGES=100`; targeted re-ingest recovered
2,692 additional releases, safely merged via `ingest.py`'s existing scoped
delete-then-insert (verified the pre-existing 2025–2026 records were preserved, not
wiped — `args.window` always has argparse defaults, so the "full wipe" branch in
`write_repo` is dead code in practice).

*Root cause 3 — notebook source corruption.* Re-executing the full 92-cell notebook
top-to-bottom (last successful full run: 2026-06-24) failed with a `SyntaxError:
unterminated string literal` in the ITS §27b/§27c cells. Diagnosis: those two cells'
JSON `source` field was stored as one list element per CHARACTER (`['i\n','m\n',...]`)
instead of per LINE — real newlines survived as bare `'\n'` elements, everything else
got a spurious trailing `\n` appended. Reconstructed correctly (strip the trailing
char only from 2-length elements) and verified via `ast.parse` before writing back;
cause of the corruption itself wasn't traced (predates this session's diff).

*Root cause 4 — pandas 3.0 dtype strictness.* After fixing #3, execution failed again:
`perm.loc[mask,'treated'] = (...).astype(int)` raised `TypeError` assigning int64 into
an int32 column — pandas 3.0.3 (installed in `.venv`) rejects this upcast that older
pandas coerced silently. Pre-existing latent bug, unrelated to the window fix, exposed
by a pandas version this notebook likely hadn't been fully re-run against. Fixed by
casting the RHS to the target column's actual dtype instead of a hardcoded `int`.

*Verification.* Full notebook re-execution succeeded (0 errors, 44/44 cells). Self-
consistency check: ITS output (N=35, all β₂/CI/p) matches pre-fix values to the exact
decimal — proof the fix didn't leak into `mart_its_dataset`'s independent path.
`psm_sensitivity.py` re-run on corrected data (63→62 matched pairs).

*Qualitative changes* (not just renumbering — prose rewritten, not macro-swapped):
Java-vs-Go and `lang_purity` no longer survive LASSO at all (was OR=2.27 significant;
11 of 18 predictors now zeroed vs. 2 before, α jumped 0.00099→0.00992). RF's top
feature changed from `lead_time_cv` to `release_to_pr_ratio`. Cross-sectional
composite-score AI-vs-non-AI gap flips from significant (p=0.042) to null (p=0.116) —
simplifies the RQ4 narrative, since the raw comparison no longer needs explaining
away. CFR and MTTR cross-sectional findings survive and slightly strengthen. GMM
cluster separation on MTTR nearly vanishes (230.5h vs 234.0h, was 286.5 vs 319.0).
H1–H5 verdicts are UNCHANGED qualitatively; H1's refutation is now cleaner (the
composite-tier Java advantage was apparently itself a window-computation artefact).
Sections touched: Abstract (EN+GR), §3.4/4.3 (N, table), §5 RQ1–RQ4 (Score
Distribution, GMM, LASSO, Per-Dim OLS, RF, Cross-Sectional, Tier-1, PSM, Rosenbaum,
Ecosystem-Specific, RQ5), Discussion (§6.1, §6.2, Rust-null), Appendix A+B.

*Known unfixed, flagged not blocking:* the anchor-validation table (angular,
kubernetes, tensorflow, vscode) has been silently EMPTY every run this session — those
four repos were never ingested into this warehouse at all (confirmed: absent from
`raw.repo_metadata`). Pre-existing, independent of D-18; the dissertation's current
anchor numbers (angular 0.57 etc.) cannot be freshly verified or reproduced from
current data. Needs a dedicated one-off ingest before the next full rebuild.

claims.yaml: every affected entry annotated with its pre-D-18 value inline for
traceability. `mise run thesis-claims` 21/21 green; `mise run thesis-build` clean
(no undefined refs/citations) at 60 pages (was 57).
