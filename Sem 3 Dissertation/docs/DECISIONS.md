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

**D-19 · Anchor validation fix + composite-mean mislabel + detection-script import
bug + a discovered (not fixed) LASSO/RF reproducibility gap (2026-08-30)**

*Discovery.* Re-read of the built PDF (routine post-D-18 sanity pass) found the
Anchor Validation table's numbers for angular/kubernetes/tensorflow were hardcoded
literals in `dissertation.tex`, never routed through `claims.yaml`, for repos with
zero rows in `raw.repo_metadata` (PROGRESS.md item 8 had already flagged this table
as "unreproducible"; this session found it was worse — untraceable, not just stale).

*Fix 1 — anchor repos.* Re-ingested the four anchors (`ingest.py --force --repos`).
This immediately corrupted the primary sample: `raw.repo_metadata`/every mart went
to N=345, because `mart_dora_proxies`'s `all_repos` CTE and (separately)
`mart_predictor_features`'s `metadata` CTE both union the full unfiltered raw event
tables — neither goes through a per-repo allowlist. Added
`anchor_validation_repos` to `dbt_project.yml` vars and filtered all four staging
models (`stg_pull_requests/releases/issues/repo_metadata`) plus the one direct
`raw.repo_metadata` bypass in `mart_predictor_features` — the earliest choke point,
so the anchors can never reach any intermediate or mart model. Verified: N back to
341 everywhere, zero anchor leakage, `thesis-claims` still 21/21 against the
pre-existing CSVs (proof the fix is a no-op for the 341's own numbers). Anchors are
ranked as external probes against the fixed 341-repo distribution (their raw DORA
proxies computed directly from `raw.*`, unioned with the sample's `mart_dora_proxies`
rows for one `percent_rank()` call, sample's own ranks never touched; tier from the
sample's own quartile cut points, not a re-run `ntile`). Notebook's anchor cell
(`cell-16-anchor`) rewritten to match, so this stays reproducible via
`mise run notebook-execute` rather than living only in an ad hoc script.
Corrected finding, not just corrected numbers: vscode has 63 GitHub Releases in the
primary window (DF=2.6/mo) — the dissertation's prior claim that vscode is
proxy-blind (Electron/Actions-only distribution, no GitHub Releases) was wrong, not
just unverifiable. New expected-ranking result: vscode/angular both land Elite as
expected; kubernetes and tensorflow are statistically tied (0.32 vs 0.33), not
cleanly ordered as the pre-registered expectation stated.

*Fix 2 — composite_mean/composite_sd mislabel.* Found while sanity-checking the
anchor fix: `claims.yaml`'s `composite_mean: 0.37` / `composite_sd: 0.13` were
labeled "all 341 repositories" but exactly match the 237-repo MTTR-observed subset
(`gmm_clusters.csv`) mean/SD, not the actual full-341 figure (0.40/0.13, confirmed
against a fresh `mart_performance_index` query, N=341). Re-sourced to a new checked
CSV (`analyses/composite_scores_full.csv`, generated by the notebook's existing
`cell-04-load` cell). `dissertation.tex` §Score Distribution also hand-typed "0.37"
as a literal instead of using the (already-existing, already-generated, just never
wired up) `\CompositeMean` macro — fixed to reference the macro.

*Fix 3 — detect_ai_signals.py couldn't import.* `WINDOW_START = ingest.WINDOW_START_D`
referenced a constant that was renamed to `DEFAULT_START` when `ingest.py` was
rewritten idempotent (commit 47fbcf8), which predates the v5 signal-channel commit
(3c884db) — meaning the v5 channels were committed without ever having been run
against live data through this script. Fixed the import; also wired the missing
`--incremental v5` CLI flag (the `signal_filter` parameter already existed in
`write_results()` but nothing ever called it with one) so re-detection can target
just the new channels instead of re-walking all 30 signals × 341 repos.

*Discovered, explicitly NOT fixed — LASSO/RF order-sensitivity.* Re-executing the
full notebook end-to-end (to regenerate the anchor CSVs through the proper pipeline
rather than leave them as a standalone script) produced small but real drift in
already-committed, already-verified headline numbers: `or_has_releases` 3.780→3.809,
`or_lead_time_cv` 1.444→1.429, `or_repo_age` 0.991→0.990, `rf_top_importance`
0.039→0.047. All `random_state=42` seeds are correctly in place (checked every
`LassoCV`/`RandomForestClassifier`/`train_test_split`/`GaussianMixture` call) — the
seeds aren't the problem. Root cause (strong circumstantial case, not proven):
`mart_analysis_base`'s materialization sorts by `composite_score DESC` with no
tiebreaker, and 144/341 repos (42%) share an exactly-tied composite score with at
least one other repo — SQL doesn't guarantee stable tie order, so the DataFrame row
order feeding `LassoCV` (5-fold CV, unshuffled by default) and
`train_test_split(..., stratify=...)` (split membership depends on input index
order even with a fixed seed) can differ across otherwise-identical dbt rebuilds.
GMM and the AI-adoption/PSM numbers did NOT drift (their checks still passed),
suggesting this is specific to CV-fold/stratified-split order-sensitivity rather
than a general instability. **Action taken:** reverted every collaterally-regenerated
file (`regression_coefficients.csv`, `rf_feature_importance.csv`, `gmm_clusters.csv`,
`rq4_ai_adopters.csv`, all affected PNGs, `dora_explorer_executed.ipynb`) to their
committed state via `git checkout`, so this session's anchor fix carries zero
collateral drift into already-examined numbers. **Not fixed:** a proper fix (stable
secondary sort key, e.g. `order by composite_score desc, repo_slug`, and/or an
explicit `shuffle=True` pre-permutation before CV) would very likely produce a
*third* set of LASSO/RF values, different from both 3.780/0.039 (currently
committed) and 3.809/0.047 (this session's accidental re-run) — which would cascade
into another full prose-and-table update across §5 RQ3 (same scale as D-18). Left
as an open item (PROGRESS.md item 9) rather than decided unilaterally, since it's a
scope decision on the same order as D-18's, not a quick fix.

claims.yaml: 27/27 verified (21 pre-existing + 6 new: 4 anchor composites, vscode
releases, composite_mean re-sourced). `mise run thesis-build` clean, 60 pages;
`mise run thesis-claims`/`notebook` clean. Defense deck (new, `defense-deck/`)
updated to match.

---

**D-20 · Independent Ch5/Ch6 examiner pass + fixes: Tier-1 N mislabel, Rosenbaum
citation misattribution, LASSO/RF gap disclosed, GMM caption/order-sensitivity
correction (2026-09-05)**

*Context.* Ch5 (Results) and Ch6 (Discussion) were fully rewritten twice (D-18,
D-19) but — per the quality board — had never once been independently examined.
Ran a fresh examiner-agent pass against RUBRIC.md, adversarially re-deriving every
headline number from source CSVs rather than trusting claims.yaml's own checks.
Verdict: Results B on #4/#6, Discussion B on #4; 3 blocking issues, 4 non-blocking.
Full report kept in session record, not reproduced here — outcomes below.

*Fix 1 — Tier-1 sensitivity N mislabel (blocking).* §5.13 said "Tier-1, $n$=38" vs.
"non-AI ($n$=174)"; §5.9 said 83 Tier-1 / 189 non-AI for the same construct three
pages earlier — an unexplained ~2x discrepancy in a number the chapter treats as
load-bearing. Root-caused to `analyses/dora_explorer.ipynb` cell `s15a-code`: the
*actual* DataFrame used for the test (`tier1_`/`non_ai_`) was already correctly
sized (independently confirmed: 83*189=15,687 matches the committed
`h5_sensitivity_tier1.csv` Deploy-Freq U-statistic exactly), but two `print()`
calls had hardcoded stale labels ("n=38"/"n=174"/"n=126") left over from an
earlier pipeline state, predating some prior fix that changed the true row counts.
The dissertation prose had transcribed the stale label, not the correct dynamic
result one line above it. **No re-analysis needed** — the OR/p-values (0.258
univariate, 0.994 controlled) were already correct; only the N labels were wrong.
Fixed the prose (38→\TierOneN, 174→\NonAiN, new claims.yaml entries `non_ai_n`/
`tier2_n`) and the notebook's hardcoded print strings (now `f"...{len(tier1_)}..."`
etc., so this can't regress silently on a future re-run).

*Fix 2 — Rosenbaum citation misattribution (blocking).* §5.14.1 cited
`\citet{rosenbaum1983}` for the Γ-sensitivity-to-hidden-bias framework; that key's
bib entry is Rosenbaum & Rubin (1983), *Biometrika* 70(1) — the foundational PSM
paper, correctly cited elsewhere (§3, PSM method) but wrong here: it does not
introduce Γ or the Wilcoxon signed-rank sensitivity bounds actually used. This is
the identical failure mode ("citation doesn't match the claim") that Examiner
Reports 1 and 3 flagged as defense-lethal for Ch2. Verified via web search
(Oxford Academic + Google Scholar, cross-checked DOI) the correct paper: Rosenbaum,
P.R. (1987), "Sensitivity analysis for certain permutation inferences in matched
observational studies," *Biometrika* 74(1):13-26, DOI 10.1093/biomet/74.1.13.
Added as `rosenbaum1987`; re-pointed the one in-text use; left the (correct)
`rosenbaum1983` PSM citation untouched.

*Fix 3 — LASSO/RF reproducibility gap disclosed in-text (blocking).* The gap found
in D-19 (order-sensitive CV/stratified-split, 144/341 repos exact-tied on
composite_score, no secondary sort key) was documented in DECISIONS.md/
PROGRESS.md but never surfaced in the dissertation itself — Ch6's Methodological
Limitations (§6.6) covered five other limitations at comparable depth but not this
one, which the project's own decision log admits is real and uncorrected. Added a
"Predictor-selection stability" paragraph to §6.6 stating the mechanism, the exact
before/after values from the two rebuilds observed during this project
(has_releases OR 3.780→3.809; top RF importance 0.039→0.047), and that the
qualitative RQ3 conclusion (release discipline dominates) is robust even though
exact coefficients are not. Still not *fixed* (that remains PROGRESS.md item 9,
same scope-gating as before) — this fix is disclosure, not resolution.

*Correction to D-19: GMM is not fully order-stable either.* While fixing an
unrelated stale caption ("GMM k=2 cluster profiles — 240 MTTR-observed repos" in
`gmm_cluster_profiles.png`; the true post-D-18 count is 237, hardcoded and never
updated in the notebook's `plt.suptitle`/`print` calls), attempted an independent
from-scratch GMM refit (fresh DuckDB query → StandardScaler → GaussianMixture,
`random_state=42`, matching the notebook's own code exactly) as a reproducibility
check, the same discipline that caught the LASSO/RF gap. Result: raw DORA
proxies/ranks were bit-for-bit identical to the committed `gmm_clusters.csv`, but
**7 of 237 borderline repositories flipped Higher/Lower cluster assignment**
between runs despite the fixed seed — the same row-order-instability root cause as
the LASSO/RF gap (no secondary sort key on `mart_analysis_base`), now confirmed to
also reach `GaussianMixture.fit_predict`, not only `LassoCV`/`train_test_split`.
D-19's claim that "GMM ... did NOT drift" was accurate for the aggregate statistics
it checked (n=182/55, Silhouette=0.113 — apparently insensitive to which specific
borderline repos land where) but incomplete as a general claim about GMM
reproducibility. **Action taken:** did not touch the committed clustering or
`gmm_clusters.csv` — regenerating from a fresh refit would have silently swapped
which specific repos appear in the figure/table without any principled reason to
prefer the new assignment over the old. Instead, fixed only the stale caption by
re-plotting `gmm_cluster_profiles.png` directly from the already-verified,
already-committed CSV (no refit), and fixed the notebook's hardcoded literals to
be dynamic. PROGRESS.md item 9 broadened to note GMM cluster membership (not just
LASSO/RF coefficients) as order-sensitive; the eventual fix (stable secondary sort
key) resolves both at once.

*Claims migration (partial, opportunistic).* Added 5 new claims.yaml entries
(`gmm_higher_composite_mean`, `gmm_lower_composite_mean`, macro fields on the two
pre-existing but macro-less `gmm_*_mttr_med` entries, `non_ai_n`, `tier2_n`) and
wired ~14 previously-bare literals across dissertation.tex + defense-deck/main.tex
to existing or new macros (GMM table Higher/Lower row, the H3 summary-table row,
RQ4's AI-signal/Tier-1/Tier-2/PSM counts). Also caught and fixed a self-inflicted
duplicate-YAML-key bug during this work (`check:` defined twice under one claim —
YAML silently keeps the last one, which was checking the wrong CSV column) via
`check_thesis.py claims` itself flagging the mismatch; this is exactly the harness
doing its job. Examiner's non-blocking findings 4-6 (figures never `\ref`'d in
prose; ~14 more defined-but-unused macros; a handful of numbers with zero
claims.yaml coverage at all — MTTR per-dimension R², the has_ai/log_contributors
correlation, ecosystem-interaction coefficients, per-channel signal counts) are
real but left for a future session; tracked as new PROGRESS.md open item 10.

claims.yaml: 30/30 verified (27 pre-existing + 1 corrected mislabel fixed in-flight
+ 5 new, net +3 after the duplicate-key self-fix). `thesis-build`/`claims`/
`notebook` all clean; dissertation 60pp, defense deck 24pp, both rebuilt.

---

**D-21 · Harden the reproducibility gap now, defer the recompute to D-16
(2026-09-05)**

*Decision (user-directed, explicit scope choice offered as 3 options).* Item 9
(D-19/D-20) spans more than LASSO/RF/GMM: `psm_sensitivity.py`'s query has no
`ORDER BY` at all, and its docstring says the greedy 1:1 matching runs "in
treated-index order" — the identical order-sensitivity class, via a different
mechanism (unordered join scan order, not tied-value percent-rank groups). D-19's
verification that PSM's aggregate 62/152 pair count and Γ values reproduce did not
rule out individual pair *identity* shifting, the same way GMM's aggregate stats
(n=182/55, Silhouette=0.113) stayed stable while 7/237 individual repos flipped
cluster label. Offered three options: (a) fix the SQL now and immediately
recompute+rewrite §5 RQ3 (D-19-sized effort, today); (b) leave entirely as-is
until D-16; (c) fix the root cause now (so the bug can't compound if the pipeline
is touched again before submission) but explicitly defer the expensive
recompute-and-rewrite to D-16's already-scheduled full rebuild, so that cost is
paid once instead of twice. Chose (c).

*What was hardened.* Added a stable secondary sort key (`repo_slug`, verified
unique: `select count(distinct repo_slug), count(*) from mart_analysis_base` →
341/341) everywhere a query feeds an order-sensitive algorithm:
- `models/marts/mart_analysis_base.sql`: `order by composite_score desc` →
  `order by composite_score desc, repo_slug`. Rebuilt via
  `dbt build --select mart_analysis_base` to confirm it compiles and the new
  order is deterministic (spot-checked: tied-0.6669 group now breaks
  alphabetically by repo_slug, not by scan order).
- `dora_explorer.ipynb` cell `cell-04-load` (feeds GMM): same fix, `ORDER BY
  composite_score DESC, repo_slug`.
- `dora_explorer.ipynb` cell `c7463210` (feeds LASSO/RF): this query had **no**
  `ORDER BY` whatsoever — it relied entirely on DuckDB's implicit table-scan
  order matching the mart's own build order, exactly the kind of unstated
  assumption that caused this gap. Added `ORDER BY repo_slug`.
- `dora_explorer.ipynb` cell `s23-code` and `scripts/psm_sensitivity.py`
  (PSM/Rosenbaum): both queries lacked any `ORDER BY`; added `ORDER BY
  repo_slug`/`ORDER BY m.repo_slug` to both, kept in lockstep since the script
  exists specifically to independently re-verify the notebook cell.
- Audited every other query against `mart_analysis_base`/`mart_performance_index`/
  `mart_dora_proxies` in the notebook (`h5-mwu-code`, `h5-olr-code`, `s15a-code`,
  `s16-code`, `s26-code`) — all use order-insensitive statistics (Mann-Whitney U,
  MLE-based `OrderedModel`, Spearman/point-biserial correlation, bootstrap
  stability curves), confirmed no fix needed there.

*What was deliberately NOT done.* No CSV in `analyses/` was regenerated; the
notebook was not re-executed; `claims.yaml`/`dissertation.tex`/the defense deck
were not touched. `git status` after this change showed exactly 3 modified files
(`mart_analysis_base.sql`, `psm_sensitivity.py`, `dora_explorer.ipynb` — source
edits only, outputs stripped) and zero changes to anything number-bearing;
`check_thesis.py all` stayed 30/30 green throughout, confirming the currently
committed numbers are untouched. The next full pipeline rebuild — D-16's
pre-submission refresh, already scheduled 4-6 weeks before submission for new
data anyway — will now produce a permanently reproducible (but likely different
from today's) set of LASSO/RF/GMM/PSM coefficients; that rebuild is where the
recompute + §5 RQ3 prose verification pass happens, not before.

PROGRESS.md item 9 updated to reflect "hardened, recompute deferred to D-16."

---

**D-22 · Closed item-10 non-blocking findings; found and fixed a stale notebook
interpretation cell contradicting its own code (2026-09-06)**

*Scope.* Worked through the four non-blocking findings from D-20's examiner pass
(PROGRESS.md item 10): unreferenced figures, incomplete claims-macro migration,
and uncovered numbers.

*(a) Figure cross-references.* All 5 figures in Ch5/6 (`fig:composite_dist`,
`fig:gmm_profiles`, `fig:rf_importance`, `fig:ai_signals`, `fig:its_panel`) were
never cited via `\ref{}` in prose, unlike all 7 tables. Added one `Figure~\ref{}`
each at the natural point in the surrounding text.

*(b) Macro migration.* Wired 17 previously-bare literals to existing or newly
`macro:`-tagged claims: `LtMedianH`/`LtNinetyH` (Score Distribution), `GmmN` +
the Table 5.2 Silhouette cell, `DfRsq`/`LtRsq`/`CfrRsq` (table + prose, 2
locations each) plus a new `MttrRsq` claim (the one row in that table with zero
registry coverage — added at the same fidelity as its three siblings: macro,
narrative source, no CSV check exists for any of the four yet), `RfAccuracy` +
a new `RfTopImportance` macro, `OrLeadTimeCv`/`OrRepoAge` (main table + prose +
the Appendix duplicate table, where `OrHasReleases`/`OrReleaseReg` were also
wired for the first time), `PostWindowPct` (4 occurrences), `EventStudyN` (2),
`ItsObsN`, `PlaceboN`. Left `MwuMttrP` deliberately unused: substituting it
would render "0.0039" (4dp) into a table cell where every neighboring row is
styled at 3dp — a real but cosmetic inconsistency not worth introducing for a
mechanical migration. `check_thesis.py claims`'s unused-macro warning is now
down to that one deliberate exception, from ~14.

*(c) Uncovered numbers — and a real bug found while verifying them.*
Independently re-verified every number examiner finding #6 flagged as having
zero claims.yaml coverage, against the live warehouse or existing CSVs, before
deciding whether to add checks:
- AI signal channel counts (`claude_coauth` 106/2,883; `copilot_coauth_vs`
  90/1,009; `agents_md` 52; `coderabbit_body` 24/7,288): confirmed exact via
  direct query against `raw.ai_signals`. Not wired to claims.yaml (narrative,
  matches the section's existing style) — low future-drift risk since these
  are raw counts from a table nothing else recomputes.
- `r(has_ai, log_contributors)`\,=\,+0.398 and univariate AI OR\,=\,0.749
  (p\,=\,0.137): independently re-ran the exact `OrderedModel`/
  `pointbiserialr` computations from cells `h5-olr-code`/`s15a-code` against
  the live warehouse — both order-insensitive statistics, both matched exactly.
  No registry entry added (would require a new CSV export for two numbers with
  low reuse-risk); logged here as verified-correct as of 2026-09-06.
- **Ecosystem-interaction coefficients** (Java stratified MWU p\,=\,0.009; AI×Java
  interaction $\hat\beta$\,=\,0.187, p\,=\,0.036): re-ran cell `s24-code`'s exact
  logic independently and found dissertation.tex's numbers exactly correct
  (0.0361 rounds to 0.036, 0.1873 to 0.187) — but discovered along the way that
  the notebook's own accompanying markdown cell (`s24-interp`) flatly
  contradicted the code above it: it asserted "no interaction term reaches
  p<0.05" and quoted a completely different, pre-D-18 set of numbers (Java
  r_rb=-0.351/p=0.016, interaction β=+0.091/p=0.357) that the current code no
  longer produces. The dissertation itself was never wrong — only this one
  interpretation cell had silently drifted from its own code after D-18's
  recompute and was never updated, sitting undetected because markdown cells
  produce no error and nothing checks prose-against-prose within the notebook.
  Rewrote the cell to match the current, verified numbers, with a note
  explaining what was wrong and why. Also gave this analysis proper CSV-backed
  coverage for the first time: added `.to_csv()` exports to `s24-code`
  (`ecosystem_ai_stratified.csv`, `ecosystem_ai_interaction_ols.csv`) and three
  new checked claims (`eco_java_ai_p`, `eco_interaction_java_p`,
  `eco_interaction_java_beta`), wired into the dissertation prose.

*Verification.* All of the above is either order-insensitive statistics (MWU,
`OrderedModel` MLE, OLS with HC3 robust SE, point-biserial/Pearson correlation)
or pure re-plotting/CSV-export from already-committed data — none of it touches
LassoCV, `train_test_split(stratify=...)`, or `GaussianMixture`, so none of it
interacts with the D-21 hardening or the deferred D-16 recompute.
`check_thesis.py all`: 33/33 claims (was 30/30 — +3 ecosystem-interaction
claims), clean build (13 cosmetic overfull hboxes, unchanged in kind from
before), clean notebook. Dissertation rebuilt (60pp), defense deck rebuilt
(unaffected, no-op).

---

**D-23 · Found and fixed 3 corrupted markdown cells in the notebook, present
since before D-18 and undetected across 6 subsequent sessions (2026-09-06)**

*Discovery.* While starting the tag-based DF sensitivity analysis (task #2),
opened `dora_explorer.ipynb`'s §27 (ITS) section for reference and found three
markdown cells rendering as unreadable single-character-per-line garbage —
the exact "one-character-per-list-element" corruption pattern D-18's log
claims was found and fixed ("two notebook cells (§27b/§27c) had corrupted
JSON source... fixed, verified via ast.parse"). Checked `git show 99af08b:...`
(the D-18 commit itself) and confirmed the corruption was **already present
at that commit** — D-18's fix either targeted different cells, or the
markdown-cell instances were never actually caught, because `ast.parse` only
validates *code* cells; nothing in the verification harness (`check_thesis.py
notebook` only checks for absent cell outputs) has ever inspected markdown
cell source integrity. The bug survived D-18, D-19, D-20, D-21, and D-22
undetected.

*Scope.* A full-notebook scan (searching for cells where every non-blank line
is ≤2 characters) found exactly 3 affected cells, all in §27 (ITS), likely
corrupted together in one bad write during that section's original authoring
(commits `da89cce`/`f70a17e`/`db71e83`, well before D-18):
- `s27-interp` — the full §27 ITS/H5 findings summary (4,032 single-character
  source elements): sample description, the cross-section-vs-ITS comparison
  table, β₃ slope interpretation, the N=25→N=35 Lead Time sensitivity note,
  and the overall H5 adjudication. The single most substantive interpretive
  cell in the ITS section.
- `6627b406` (§27b, Robustness Checks — Placebo Test + Threshold Sensitivity,
  358 elements) and `3bc9732d` (§27c, Example Repository — ITS Visual,
  272 elements).

*Fix.* For each cell, reconstructed the intended text by joining all source
fragments and stripping the erroneous per-character newlines (this recovers
the correct character sequence, since the corruption only mis-placed
newlines, it didn't drop or duplicate any content), then manually reinserted
correct markdown structure (headers, blank-line paragraph breaks, the
table's `|---|` syntax, numbered/bulleted lists) matching the style of
uncorrupted neighboring cells. Verified via a byte-for-byte assertion
(reconstructed-corrupted text with newlines stripped == fixed text with
newlines stripped) *before* writing each cell, so the fix could not
silently alter or drop any number or word — this was a pure structural
repair, zero content change. Re-scanned the full notebook afterward (two
different heuristics: >50% single-char lines, and the stricter all-non-blank-
lines-≤2-chars signature) and found no further instances.

*Why this matters for defense.* This is exactly the class of thing an
examiner or supervisor could stumble onto if asked to inspect the notebook
directly (a completely reasonable defense request, since the notebook is
this project's claimed "reproducible source"), and it would have looked
alarming — a supposedly rigorous, verified analysis with unreadable
interpretation cells — even though no actual number or conclusion was ever
wrong. Notebook file size dropped from 258,789 to 212,705 bytes after the
fix (removing thousands of redundant single-character JSON array entries),
consistent with the diagnosis.

*Verification.* `check_thesis.py all`: 33/33 claims (unchanged — this touched
only markdown prose, no computed values), clean build, clean notebook.
Committed standalone, separate from the tag-sensitivity analysis (task #2)
in progress in the same session, so this fix's diff is unambiguous: exactly
one file, `dora_explorer.ipynb`, no other changes.

---

**D-24 · Tag-based DF sensitivity check (task #2, fetched 2026-08-16, run
2026-09-06)**

*What.* Computed an independent DF proxy from `data/tags_raw.csv` (168,859
tag records, fetched 2026-08-16, 334/341 sample repos have $\geq$1 tag) and
compared it against the existing GitHub-Releases-based `deployment_frequency`,
as a construct-validity sensitivity check: does DF\_releases understate
delivery frequency for repositories that version via tags without publishing
GitHub Releases (the same failure mode the anchor validation found externally
for microsoft/vscode, D-19)?

*Methodological catch before trusting the numbers.* A naive raw tag-count
badly overstates DF for monorepos with per-package tagging conventions:
gradio-app/gradio fires one tag per sub-package per release (e.g.
`gradio@6.24.0`, `@gradio/core@1.11.0`, `@gradio/client@2.5.0`, all at the
identical timestamp) — 5,890 raw tag rows but only 356 distinct release
events, a 16.5x inflation factor. Verified several other releases-blind
candidates (django/django, netty/netty, rust-lang/cargo: ~1:1 tag-to-event
ratio; apache/flink: 1.3x) were not similarly affected before concluding the
fix (deduplicate on repo\_slug+timestamp) was necessary and sufficient, not
an overcorrection. Uncorrected, Pearson r was 0.178 and gradio's rate was an
implausible 130/month; corrected, r=0.418 and gradio is 7.3/month.

*Result.* Spearman $\rho$=0.816 ($p<0.001$, $n$=341) between DF\_releases and
the corrected tag-based proxy — strong rank agreement, supporting DF's
construct validity overall. 26/341 repositories (7.6\%) are releases-blind
but tag-active (DF\_releases=0 despite genuine ongoing versioning) —
including django/django, netty/netty, rust-lang/cargo, apache/flink,
eclipse-vertx/vert.x. A further 31/341 (9.1\%) show neither signal — genuinely
no DF signal, not a proxy artefact. This is a positive result for the
dissertation: it strengthens DF\_releases as a valid ordinal proxy while
giving the pre-existing "GitHub Releases misses deployments" limitation
(§6.6) a quantified scope (7.6\% of the sample, not the whole sample) instead
of an unquantified caveat.

*Implementation.* Added as a proper new notebook section (`s26b-md`/
`s26b-code`/`s26b-interp`, immediately after the existing RQ5 proxy-stability
work, §26) rather than a one-off script — matches the project's existing
"every analysis lives in the notebook" convention. Two CSVs:
`tag_df_sensitivity.csv` (per-repo) and `tag_df_summary.csv` (the 7
summary statistics, added specifically so the correlation/count claims have
a real row to check against — `check_thesis.py`'s check types don't support
checking a computed statistic directly against a per-repo CSV). Three new
checked claims (`tag_df_spearman`, `tag_df_releases_blind_n`,
`tag_df_both_zero_n`). New dissertation subsection §5.19.1 ("Tag-Based
Sensitivity Check") under RQ5, plus a quantified addition to the existing
Proxy Validity limitations paragraph in §6.6. Added missing `\label{}`s to
the Anchor Validation and RQ5 sections so both new cross-references resolve
via `\ref{}` rather than a hardcoded section number.

*Scope note.* This does not change any existing DF value, composite score,
or tier — it is a sensitivity/validation check alongside the existing proxy,
not a replacement for it. No interaction with the D-21 reproducibility
hardening or the deferred D-16 recompute.

`check_thesis.py all`: 36/36 claims (+3), clean build (61pp, was 60), clean
notebook.
