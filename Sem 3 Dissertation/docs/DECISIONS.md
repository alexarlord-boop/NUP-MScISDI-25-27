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
