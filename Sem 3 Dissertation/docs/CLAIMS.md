# Results Provenance Registry (generated)

Generated from `dora-oss-dbt/claims.yaml` on 2026-09-07 — do not edit;
edit claims.yaml and run `mise run thesis-gen`. Rows with ✓ are verified
automatically against analysis CSVs by `mise run thesis-claims`.

| Claim | Value | Macro | Source | Auto-check |
|---|---|---|---|---|
| Total repositories in the DORA sample across six ecosystems. | 341 | `\SampleN` | scripts/ingest.py candidate selection; mart tables in data/warehouse.duckdb. |  |
| Primary DORA measurement window (24 months). | January 2023 -- December 2024 |  | scripts/ingest.py default window; docs/DECISIONS.md D-02. |  |
| Mean composite DORA score, all 341 repositories. Was 0.40 pre-D-25 (percent_rank null-handling fix — see D-25). | 0.41 | `\CompositeMean` | analyses/composite_scores_full.csv (mart_performance_index, N=341). | ✓ |
| SD of composite DORA score, all 341 repositories. Unchanged by D-25 (check_thesis.py supports mean/median aggregates only, not stdev; manually verified 0.1339 -> 0.13). | 0.13 | `\CompositeSd` | analyses/composite_scores_full.csv (mart_performance_index, N=341). |  |
| Range of composite scores; top repo dtolnay/syn (0.73). Was "0.05--0.86" (top repo facebook/flow, an artifact of the null-handling bug fixed in D-25 -- facebook/flow had zero merged PRs in-window, so its null lead-time/CFR ranks were mis-scored near-best instead of neutral). Was 0.18--0.73 (gedoor/MyBookshelf) pre-D-18. | 0.06 -- 0.73 |  | analyses/composite_scores_full.csv (mart_performance_index, N=341). |  |
| microsoft/vscode composite score against the 341-repo distribution. Was 0.52 pre-D-25 (the anchor cell had its own inline copy of the null-handling bug fixed mart-side in D-25; fixed here too for consistency). Tier unchanged (Elite). | 0.56 | `\AnchorVscodeComposite` | analyses/anchor_validation.csv. | ✓ |
| angular/angular composite score against the 341-repo distribution. Was 0.50 pre-D-25. Tier unchanged (Elite). | 0.51 | `\AnchorAngularComposite` | analyses/anchor_validation.csv. | ✓ |
| tensorflow/tensorflow composite score against the 341-repo distribution. Was 0.33 pre-D-25. Tier unchanged (Medium). | 0.35 | `\AnchorTensorflowComposite` | analyses/anchor_validation.csv. | ✓ |
| kubernetes/kubernetes composite score against the 341-repo distribution. Was 0.32 pre-D-25. Tier unchanged (Medium). | 0.34 | `\AnchorKubernetesComposite` | analyses/anchor_validation.csv. | ✓ |
| microsoft/vscode GitHub Releases published in the primary window -- vscode DOES use GitHub Releases (corrects prior dissertation text claiming it doesn't). | 63 | `\AnchorVscodeReleases` | analyses/anchor_validation.csv. | ✓ |
| Median lead time (hours) across sample. Was 16 pre-D-18. | 15 | `\LtMedianH` | analyses/dora_explorer.ipynb (score distribution section). |  |
| 90th percentile lead time (hours). Was 1,834 pre-D-18 — the old figure was inflated by PRs merged in-window but opened years earlier, outside it; window-restricting the CYCLE-TIME COMPUTATION itself (not just which PRs count) via merged_at-month filtering removes this. | 103 | `\LtNinetyH` | analyses/dora_explorer.ipynb (score distribution section). |  |
| Repositories with non-null MTTR used for GMM. Was 268 pre-D-18. | 237 | `\GmmN` | analyses/gmm_clusters.csv | ✓ |
| Silhouette at k=2 (selected); weak tier separation. Was 0.211 pre-D-18, 0.113 pre-D-25 (percent_rank null-handling fix changed the lt_rank/cfr_rank/mttr_rank input features GMM clusters on). | 0.184 | `\GmmSilhouette` | analyses/dora_explorer.ipynb (GMM model selection); gmm_model_selection.png. |  |
| Repositories in "Higher" GMM cluster. Was 196 pre-D-18. | 182 | `\GmmHigherN` | analyses/gmm_clusters.csv | ✓ |
| Repositories in "Lower" GMM cluster. Was 72 pre-D-18. | 55 | `\GmmLowerN` | analyses/gmm_clusters.csv | ✓ |
| Median MTTR (h), Higher cluster. Was 286.5 pre-D-18 — the two clusters now barely differ on MTTR at all (230.5 vs 234.0, a 3.5h gap vs the old 32.5h gap), further supporting the continuous-spectrum reading. | 230.5 | `\GmmHigherMttrMed` | analyses/gmm_clusters.csv | ✓ |
| Median MTTR (h), Lower cluster. Was 319.0 pre-D-18. | 234.0 | `\GmmLowerMttrMed` | analyses/gmm_clusters.csv | ✓ |
| Mean composite score, Higher GMM cluster (n=182). Indistinguishable from the Lower cluster mean — the basis for H3's "continuous spectrum" reading. Was 0.37 pre-D-25. | 0.41 | `\GmmHigherComposite` | analyses/gmm_clusters.csv | ✓ |
| Mean composite score, Lower GMM cluster (n=55). Was 0.37 pre-D-25. | 0.41 | `\GmmLowerComposite` | analyses/gmm_clusters.csv | ✓ |
| McFadden pseudo-R2 of full ordinal logistic model. Was 0.195 pre-D-18, 0.139 pre-D-25 (percent_rank null-handling fix, see D-25 — composite_score/tier changed for ~30% of the sample). | 0.149 | `\McFaddenR` | analyses/dora_explorer.ipynb (LASSO ordinal section). |  |
| Odds ratio, has_releases -> higher tier (strongest predictor). Was 5.259 pre-D-18, 3.780 pre-D-25. | 7.674 | `\OrHasReleases` | analyses/regression_coefficients.csv | ✓ |
| Odds ratio, release_regularity (mean inter-release interval). Was 0.011 pre-D-18, 0.035 pre-D-25. | 0.050 | `\OrReleaseReg` | analyses/regression_coefficients.csv | ✓ |
| Odds ratio, lead time CV (counterintuitive positive direction). Was 1.585 pre-D-18, 1.444 pre-D-25. | 1.378 | `\OrLeadTimeCv` | analyses/regression_coefficients.csv | ✓ |
| Odds ratio, repository age in months (older = worse). Was 0.986 pre-D-18, 0.991 pre-D-25. | 0.990 | `\OrRepoAge` | analyses/regression_coefficients.csv | ✓ |
| R2 of Deploy Frequency OLS (most predictable dimension). Was 0.675 pre-D-18. | 0.648 | `\DfRsq` | analyses/dora_explorer.ipynb (per-dimension OLS section). |  |
| R2 of Lead Time OLS. Was 0.382 pre-D-18, 0.294 pre-D-25 (percent_rank null-handling fix, D-25). | 0.309 | `\LtRsq` | analyses/dora_explorer.ipynb (per-dimension OLS section). |  |
| R2 of CFR OLS — CFR is essentially unpredictable (F p=0.0328, borderline). Was 0.051 (F p=0.503) pre-D-18 — note CFR OLS crossed from clearly-ns to borderline-significant; treat cautiously, R2 is still small. Unchanged by D-25 (only 6/341 repos have null CFR; median-imputation barely moves the fit). | 0.088 | `\CfrRsq` | analyses/dora_explorer.ipynb (per-dimension OLS section). |  |
| R2 of MTTR OLS (per-dimension, n=341 with median-imputed nulls). Was 0.100 (omnibus F p=0.010, marginally significant) pre-D-25; D-25's percent_rank null-handling fix (104/341 repos have null MTTR, the largest null-affected dimension) changed the omnibus F-test to p=0.370 — MTTR per-dimension prediction is now clearly non-significant, not merely weak. A genuine qualitative change, not just renumbering. | 0.057 | `\MttrRsq` | analyses/dora_explorer.ipynb (per-dimension OLS section). |  |
| DF OLS Java-vs-Go p-value (H1 refutation evidence). Was 0.726 pre-D-18. | 0.778 |  | analyses/dimension_coefficients.csv | ✓ |
| Random Forest held-out accuracy (%, baseline 25%). Was 46.6 pre-D-18. | 39.8 | `\RfAccuracy` | analyses/dora_explorer.ipynb (RF robustness section). |  |
| Top RF permutation importance (release_to_pr_ratio, unchanged top feature across D-18/D-25). Was 0.073 (lead_time_cv) pre-D-18, 0.039 pre-D-25 (percent_rank null-handling fix). D-25 also moved release_regularity out of the top 5 entirely (was 2nd at 0.032, now near-zero/negative) — release-discipline features no longer "jointly dominate" RF the way LASSO/OLR still shows for release_regularity; prose updated to state this honestly rather than carry the old framing. | 0.061 | `\RfTopImportance` | analyses/rf_feature_importance.csv | ✓ |
| AI detection channels (14 file, 10 reviewer-bot, 9 co-authorship). | 33 | `\AiChannelsN` | scripts/detect_ai_signals.py (v4 signal list). |  |
| Repositories with at least one AI signal. | 152 | `\AiReposN` | analyses/rq4_ai_adopters.csv | ✓ |
| Repositories with no AI signal (used as the non-AI comparison group throughout RQ4, including the Tier-1 sensitivity subset). Derived — SampleN (341) minus AiReposN (152). | 189 | `\NonAiN` | analyses/composite_scores_full.csv (341) minus analyses/rq4_ai_adopters.csv (152). |  |
| AI-signal repositories as % of sample (152/341). | 44.6 | `\AiRatePct` | derived from ai_repos_n / sample_n. |  |
| Repositories meeting Tier-2 (broad co-authorship) criteria. AiReposN (152) - TierOneN (83). | 69 | `\TierTwoN` | analyses/rq4_ai_adopters.csv | ✓ |
| Repositories meeting Tier-1 (high-confidence) criteria. | 83 | `\TierOneN` | analyses/rq4_ai_adopters.csv | ✓ |
| Manual ground-truth validation precision. | 82% (14/17) |  | scripts/validate_gt.py; gt_results.json. |  |
| Share of datable adopters (130/151) with first signal after the 2023-24 DORA window. | 86 | `\PostWindowPct` | analyses/rq4_ai_adopters.csv (ai_adoption_month); detect_ai_signals.py. |  |
| MWU p, composite score, AI vs non-AI — non-significant. Was 0.042 (significant) pre-D-18, 0.1163 pre-D-25 (percent_rank null-handling fix, D-25). | 0.8229 | `\MwuCompP` | analyses/h5_mannwhitney.csv | ✓ |
| Rank-biserial r, composite (positive = AI ranks worse; ns). Was +0.128 pre-D-18, +0.099 pre-D-25. | +0.014 | `\MwuCompR` | analyses/h5_mannwhitney.csv | ✓ |
| MWU p, CFR (Bonferroni-significant; selection artefact). Was 0.0004 pre-D-18. | 0.0001 | `\MwuCfrP` | analyses/h5_mannwhitney.csv | ✓ |
| Rank-biserial r, CFR. Was +0.164 pre-D-18. | +0.172 | `\MwuCfrR` | analyses/h5_mannwhitney.csv | ✓ |
| MWU p, MTTR rank — NOW NON-SIGNIFICANT (was Bonferroni-significant). Was 0.011 pre-D-18, 0.0039 pre-D-25 (percent_rank null-handling fix, D-25 — MTTR is the dimension with by far the most nulls, 104/341, so most exposed to this fix). A genuine qualitative reversal, not just renumbering — the "AI repos rank worse on MTTR" cross-sectional finding no longer holds. | 0.5042 | `\MwuMttrP` | analyses/h5_mannwhitney.csv | ✓ |
| AI ordinal OR, univariate (has_ai only, no controls). Was 0.749 (p=0.137) pre-D-25 (percent_rank null-handling fix, D-25). | 0.939 (p=0.746) |  | analyses/dora_explorer.ipynb (H5 ordinal regression section). |  |
| AI ordinal OR after confounder control (attenuates to ns, though closer to the 0.05 threshold than the univariate estimate). Was 0.631 (p=0.057) pre-D-18, 0.722 (p=0.171) pre-D-25 (percent_rank null-handling fix, D-25 — this entry was not updated when the dissertation text was, found and fixed during the D-25/D-26 confirming re-examination). | 0.640 (p=0.064) |  | analyses/dora_explorer.ipynb (H5 ordinal regression section). |  |
| Matched AI/control pairs (0.464 SD caliper); all outcomes ns after matching. Was 63 pairs (0.41 SD caliper) pre-D-18. | 62 | `\PsmPairsN` | analyses/dora_explorer.ipynb (PSM section); psm_results.png. | ✓ |
| Rosenbaum Gamma* for "AI better on Deploy Freq" turning significant post-match — fragile (near Gamma=1), consistent with DF's near-significant directional advantage for AI (p=0.069 in the matched comparison). Unchanged by D-18. | 1.05 | `\GammaDfBetter` | analyses/psm_sensitivity.csv | ✓ |
| Rosenbaum Gamma* for "AI worse on CFR" turning significant post-match — the fragile bound, consistent with CFR being the one dimension significant pre-matching. Was 1.2 pre-D-18. | 1.15 | `\GammaCfrWorse` | analyses/psm_sensitivity.csv | ✓ |
| Rosenbaum Gamma* for "AI better on Composite" turning significant post-match — fragile bound. | 1.20 | `\GammaCompositeBetter` | analyses/psm_sensitivity.csv | ✓ |
| Rosenbaum Gamma* for "AI worse on Composite" turning significant post-match — sturdy bound. Was 2.20 pre-D-25 (percent_rank null-handling fix, D-25). | 2.30 | `\GammaCompositeWorse` | analyses/psm_sensitivity.csv | ✓ |
| Rosenbaum Gamma* for Lead Time, both directions — the sturdiest matched null (p=0.901 at Gamma=1; requires the most hidden bias to overturn either direction). Was better 1.6/worse 1.75 pre-D-18, better 1.7/worse 1.65 pre-D-25. | better 1.6 / worse 1.7 |  | analyses/psm_sensitivity.csv |  |
| Java-ecosystem AI-adoption Deploy Frequency effect, stratified MWU (41 AI vs 26 non-AI repos). | 0.009 | `\EcoJavaAiP` | analyses/ecosystem_ai_stratified.csv | ✓ |
| AI x Java interaction term, OLS (df_rank ~ has_ai x ecosystem + controls, HC3 robust SE). The one ecosystem interaction reaching significance. | 0.036 | `\EcoInteractionJavaP` | analyses/ecosystem_ai_interaction_ols.csv | ✓ |
| AI x Java interaction coefficient (same model as eco_interaction_java_p). | 0.187 | `\EcoInteractionJavaBeta` | analyses/ecosystem_ai_interaction_ols.csv | ✓ |
| Repositories with >=3 months pre/post for the event study. | 20 | `\EventStudyN` | analyses/dora_explorer.ipynb (event study section). |  |
| ITS-eligible repositories (>=12 months pre and post adoption). | 35 | `\ItsN` | analyses/dora_explorer.ipynb (ITS section, §27); its_panel_results.png. |  |
| Repository-month observations in the ITS panel (Jan 2021 - Jun 2026). | 10,968 | `\ItsObsN` | analyses/dora_explorer.ipynb (ITS section, §27). |  |
| ITS Lead Time level change at adoption (hours) — wrong direction for H5. | +47.5 | `\ItsLtLevel` | analyses/dora_explorer.ipynb (ITS section, §27). |  |
| 95% CI for ITS Lead Time level change. | [$-$3.1, +98.1] | `\ItsLtCi` | analyses/dora_explorer.ipynb (ITS section, §27). |  |
| p-value for ITS Lead Time level change (ns at 0.05). | 0.066 | `\ItsLtP` | analyses/dora_explorer.ipynb (ITS section, §27). |  |
| Placebo permutations; real estimates near permutation median. | 500 | `\PlaceboN` | analyses/dora_explorer.ipynb (ITS robustness, §27b); its_robustness.png. |  |
| Repositories at the >=6-month sensitivity threshold (LT +24.2h, same direction). | 43 |  | analyses/dora_explorer.ipynb (ITS robustness, §27b). |  |
| Minimum activity for reliable LT estimation. Was "45% of sample" pre-D-18. | >=600 merged PRs (met by 32% of sample, 109/341) |  | analyses/dora_explorer.ipynb (proxy stability, RQ5); rq5_proxy_stability.png. |  |
| Repositories with reliable (event-volume-sufficient) MTTR. Was "70%" pre-D-18 (different, non-null-coverage definition — see D-18 note). | >=50 events (met by 32% of sample, 108/341) |  | analyses/dora_explorer.ipynb (proxy stability, RQ5). |  |
| Repositories meeting >=5 releases for reliable DF. Was 77% pre-D-18. | 69% (234/341) |  | analyses/dora_explorer.ipynb (proxy stability, RQ5). |  |
| Spearman rho between DF_releases and an independent tag-based DF proxy (deduplicated on repo_slug+timestamp to avoid monorepo per-package tag inflation), n=341. Strong rank agreement supports DF_releases construct validity. | 0.816 | `\TagDfSpearman` | analyses/tag_df_summary.csv | ✓ |
| Sample repos with DF_releases=0 but genuine tag-based versioning activity (releases-blind but tag-active) — quantifies in-sample the same construct-validity gap the anchor validation found externally for vscode (D-19). | 26 | `\TagDfBlindN` | analyses/tag_df_summary.csv | ✓ |
| Sample repos with neither DF_releases nor tag-based versioning activity in-window — no proxy artefact, genuinely no DF signal. | 31 | `\TagDfBothZeroN` | analyses/tag_df_summary.csv | ✓ |
