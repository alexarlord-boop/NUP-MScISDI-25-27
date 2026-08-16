# Results Provenance Registry (generated)

Generated from `dora-oss-dbt/claims.yaml` on 2026-08-16 — do not edit;
edit claims.yaml and run `mise run thesis-gen`. Rows with ✓ are verified
automatically against analysis CSVs by `mise run thesis-claims`.

| Claim | Value | Macro | Source | Auto-check |
|---|---|---|---|---|
| Total repositories in the DORA sample across six ecosystems. | 341 | `\SampleN` | scripts/ingest.py candidate selection; mart tables in data/warehouse.duckdb. |  |
| Primary DORA measurement window (24 months). | January 2023 -- December 2024 |  | scripts/ingest.py default window; docs/DECISIONS.md D-02. |  |
| Mean composite DORA score, all 341 repositories. | 0.41 | `\CompositeMean` | analyses/dora_explorer.ipynb (score distribution section). |  |
| SD of composite DORA score, all 341 repositories. | 0.10 | `\CompositeSd` | analyses/dora_explorer.ipynb (score distribution section). |  |
| Range of composite scores; top repo gedoor/MyBookshelf (0.73). | 0.18 -- 0.73 |  | analyses/dora_explorer.ipynb (score distribution section). |  |
| Median lead time (hours) across sample. | 16 | `\LtMedianH` | analyses/dora_explorer.ipynb (score distribution section). |  |
| 90th percentile lead time (hours). | 1,834 | `\LtNinetyH` | analyses/dora_explorer.ipynb (score distribution section). |  |
| Repositories with non-null MTTR used for GMM. | 268 | `\GmmN` | analyses/gmm_clusters.csv | ✓ |
| Silhouette at k=2 (selected); weak tier separation. | 0.211 | `\GmmSilhouette` | analyses/dora_explorer.ipynb (GMM model selection); gmm_model_selection.png. |  |
| Repositories in "Higher" GMM cluster. | 196 | `\GmmHigherN` | analyses/gmm_clusters.csv | ✓ |
| Repositories in "Lower" GMM cluster. | 72 | `\GmmLowerN` | analyses/gmm_clusters.csv | ✓ |
| Median MTTR (h), Higher cluster. | 286.5 |  | analyses/gmm_clusters.csv | ✓ |
| Median MTTR (h), Lower cluster. | 319.0 |  | analyses/gmm_clusters.csv | ✓ |
| McFadden pseudo-R2 of full ordinal logistic model. | 0.195 | `\McFaddenR` | analyses/dora_explorer.ipynb (LASSO ordinal section). |  |
| Odds ratio, has_releases -> higher tier (strongest predictor). | 5.259 | `\OrHasReleases` | analyses/regression_coefficients.csv | ✓ |
| Odds ratio, release_regularity (mean inter-release interval). | 0.011 | `\OrReleaseReg` | analyses/regression_coefficients.csv | ✓ |
| Odds ratio, lead time CV (counterintuitive positive direction). | 1.585 | `\OrLeadTimeCv` | analyses/regression_coefficients.csv | ✓ |
| Odds ratio, Java vs Go on composite tier. | 2.270 | `\OrJavaGo` | analyses/regression_coefficients.csv | ✓ |
| p-value for Java vs Go. | 0.011 | `\PJavaGo` | analyses/regression_coefficients.csv | ✓ |
| Odds ratio, repository age in months (older = worse). | 0.986 | `\OrRepoAge` | analyses/regression_coefficients.csv | ✓ |
| Odds ratio, language purity. | 0.984 | `\OrLangPurity` | analyses/regression_coefficients.csv | ✓ |
| R2 of Deploy Frequency OLS (most predictable dimension). | 0.675 | `\DfRsq` | analyses/dora_explorer.ipynb (per-dimension OLS section). |  |
| R2 of Lead Time OLS. | 0.382 | `\LtRsq` | analyses/dora_explorer.ipynb (per-dimension OLS section). |  |
| R2 of CFR OLS — CFR is essentially unpredictable (F p=0.503). | 0.051 | `\CfrRsq` | analyses/dora_explorer.ipynb (per-dimension OLS section). |  |
| DF OLS Java-vs-Go p-value (H1 refutation evidence). | 0.726 |  | analyses/dimension_coefficients.csv | ✓ |
| Random Forest held-out accuracy (%, baseline 25%). | 46.6 | `\RfAccuracy` | analyses/dora_explorer.ipynb (RF robustness section). |  |
| Top RF permutation importance (lead_time_cv). | 0.073 |  | analyses/rf_feature_importance.csv | ✓ |
| AI detection channels (14 file, 10 reviewer-bot, 9 co-authorship). | 33 | `\AiChannelsN` | scripts/detect_ai_signals.py (v4 signal list). |  |
| Repositories with at least one AI signal. | 152 | `\AiReposN` | analyses/rq4_ai_adopters.csv | ✓ |
| AI-signal repositories as % of sample (152/341). | 44.6 | `\AiRatePct` | derived from ai_repos_n / sample_n. |  |
| Repositories meeting Tier-1 (high-confidence) criteria. | 83 | `\TierOneN` | analyses/rq4_ai_adopters.csv | ✓ |
| Manual ground-truth validation precision. | 82% (14/17) |  | scripts/validate_gt.py; gt_results.json. |  |
| Share of datable adopters (130/151) with first signal after the 2023-24 DORA window. | 86 | `\PostWindowPct` | analyses/rq4_ai_adopters.csv (ai_adoption_month); detect_ai_signals.py. |  |
| MWU p, composite score, AI vs non-AI (AI worse). | 0.042 | `\MwuCompP` | analyses/h5_mannwhitney.csv | ✓ |
| Rank-biserial r, composite (positive = AI ranks worse). | +0.128 | `\MwuCompR` | analyses/h5_mannwhitney.csv | ✓ |
| MWU p, CFR (Bonferroni-significant; selection artefact). | 0.0004 | `\MwuCfrP` | analyses/h5_mannwhitney.csv | ✓ |
| Rank-biserial r, CFR. | +0.164 | `\MwuCfrR` | analyses/h5_mannwhitney.csv | ✓ |
| MWU p, MTTR rank. | 0.011 | `\MwuMttrP` | analyses/h5_mannwhitney.csv | ✓ |
| AI ordinal OR after confounder control (attenuates to ns). | 0.631 (p=0.057) |  | analyses/dora_explorer.ipynb (H5 ordinal regression section). |  |
| Matched AI/control pairs (0.41 SD caliper); all outcomes ns after matching. | 63 | `\PsmPairsN` | analyses/dora_explorer.ipynb (PSM section); psm_results.png. | ✓ |
| Rosenbaum Gamma* for "AI better on Deploy Freq" turning significant post-match — fragile (near Gamma=1), consistent with DF's near-significant directional advantage for AI (p=0.328 in the matched comparison). | 1.05 | `\GammaDfBetter` | analyses/psm_sensitivity.csv | ✓ |
| Rosenbaum Gamma* for "AI worse on CFR" turning significant post-match — the fragile bound, consistent with CFR being the one dimension significant pre-matching. | 1.2 | `\GammaCfrWorse` | analyses/psm_sensitivity.csv | ✓ |
| Rosenbaum Gamma* for Lead Time, both directions — the sturdiest matched null (p=0.887 at Gamma=1; requires the most hidden bias to overturn either direction). | better 1.6 / worse 1.75 |  | analyses/psm_sensitivity.csv |  |
| Repositories with >=3 months pre/post for the event study. | 20 | `\EventStudyN` | analyses/dora_explorer.ipynb (event study section). |  |
| ITS-eligible repositories (>=12 months pre and post adoption). | 35 | `\ItsN` | analyses/dora_explorer.ipynb (ITS section, §27); its_panel_results.png. |  |
| Repository-month observations in the ITS panel (Jan 2021 - Jun 2026). | 10,968 | `\ItsObsN` | analyses/dora_explorer.ipynb (ITS section, §27). |  |
| ITS Lead Time level change at adoption (hours) — wrong direction for H5. | +47.5 | `\ItsLtLevel` | analyses/dora_explorer.ipynb (ITS section, §27). |  |
| 95% CI for ITS Lead Time level change. | [$-$3.1, +98.1] | `\ItsLtCi` | analyses/dora_explorer.ipynb (ITS section, §27). |  |
| p-value for ITS Lead Time level change (ns at 0.05). | 0.066 | `\ItsLtP` | analyses/dora_explorer.ipynb (ITS section, §27). |  |
| Placebo permutations; real estimates near permutation median. | 500 | `\PlaceboN` | analyses/dora_explorer.ipynb (ITS robustness, §27b); its_robustness.png. |  |
| Repositories at the >=6-month sensitivity threshold (LT +24.2h, same direction). | 43 |  | analyses/dora_explorer.ipynb (ITS robustness, §27b). |  |
| Minimum activity for reliable LT estimation. | >=600 merged PRs (met by 45% of sample) |  | analyses/dora_explorer.ipynb (proxy stability, RQ5); rq5_proxy_stability.png. |  |
| Repositories with reliable MTTR (30% structurally missing). | 70% |  | analyses/dora_explorer.ipynb (proxy stability, RQ5). |  |
| Repositories meeting >=5 releases for reliable DF. | 77% |  | analyses/dora_explorer.ipynb (proxy stability, RQ5). |  |
