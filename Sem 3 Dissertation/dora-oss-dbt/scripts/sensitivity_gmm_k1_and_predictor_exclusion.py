#!/usr/bin/env python3
"""
Three supervisor-requested sensitivity checks, batched because they share the
same data-loading code as analyses/dora_explorer.ipynb cells 22 (GMM) and 27/32
(feature matrix / per-dimension OLS). Read-only against the warehouse; does not
touch the committed notebook, dbt models, or claims.yaml.

1. GMM k=1 baseline (PDF p44): "Consider a one-component baseline where
   appropriate." Cell 22 already has `if k > 1` guarding the silhouette call
   (silhouette is undefined for a single cluster) but the loop itself only
   ever tries k in (2, 3, 4) -- k=1 was never actually fit.

2. Per-dimension OLS, Deploy Frequency, excluding has_releases/release_regularity
   (PDF p46): "rerun a sensitivity model without directly overlapping predictors."

3. Per-dimension OLS, Lead Time, excluding lead_time_cv (PDF p47): "the same
   possible overlap applies here" -- same circularity, confirmed 2026-10-31 to
   target Lead Time / lead_time_cv, not CFR/log-Contributors.
"""
import warnings

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.impute import SimpleImputer
from sklearn.mixture import GaussianMixture
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

OUT_DIR = Path("analyses")
conn = duckdb.connect("data/warehouse.duckdb", read_only=True)

# ── Shared load (mirrors notebook cell 27) ────────────────────────────────────
base_df = conn.execute("""
    SELECT repo_slug, composite_score, performance_tier, ecosystem,
           log_stars, log_forks, external_tracker,
           df_rank, lt_rank, cfr_rank, mttr_rank, mttr_p50_hours
    FROM mart_analysis_base
    ORDER BY repo_slug
""").df()
feat_df = conn.execute("""
    SELECT repo_slug, repo_age_months, contributor_count, log_contributors,
           lang_purity, pr_velocity, lead_time_cv, release_regularity, bug_rate,
           CAST(has_releases AS INTEGER) AS has_releases
    FROM mart_predictor_features
""").df()
extra_df = conn.execute("""
    WITH monthly_pr AS (
        SELECT repo_slug, date_trunc('month', merged_at::timestamp) AS month, count(*) AS n_prs
        FROM raw.pull_requests WHERE merged_at IS NOT NULL GROUP BY 1, 2
    ),
    pvc AS (
        SELECT repo_slug,
               CASE WHEN avg(n_prs) > 0 AND count(*) >= 3
                    THEN round(stddev(n_prs) / avg(n_prs), 4) ELSE NULL END AS pr_volume_cv
        FROM monthly_pr GROUP BY 1
    ),
    rtp AS (
        SELECT repo_slug, round(total_releases::double / nullif(total_prs, 0), 4) AS release_to_pr_ratio
        FROM mart_dora_proxies
    )
    SELECT p.repo_slug, pvc.pr_volume_cv, rtp.release_to_pr_ratio
    FROM (SELECT DISTINCT repo_slug FROM mart_dora_proxies) p
    LEFT JOIN pvc USING (repo_slug) LEFT JOIN rtp USING (repo_slug)
""").df()

reg_df = base_df.merge(feat_df, on="repo_slug", how="left").merge(extra_df, on="repo_slug", how="left")
ECOSYSTEMS = ["Java", "JavaScript", "Python", "Rust", "TypeScript"]
for eco in ECOSYSTEMS:
    reg_df[f"eco_{eco}"] = (reg_df["ecosystem"] == eco).astype(float)
reg_df["external_tracker"] = reg_df["external_tracker"].astype(float)

ECO_FEATS = [f"eco_{e}" for e in ECOSYSTEMS]
STRUCT_FEATS = ["log_contributors", "repo_age_months", "log_stars", "log_forks", "lang_purity"]
BEHAV_FEATS = ["pr_velocity", "lead_time_cv", "release_regularity", "bug_rate", "has_releases",
               "pr_volume_cv", "release_to_pr_ratio"]
OTHER_FEATS = ["external_tracker"]
FEATURES_FULL = ECO_FEATS + STRUCT_FEATS + BEHAV_FEATS + OTHER_FEATS

print("=" * 70)
print("1. GMM k=1 baseline")
print("=" * 70)
DIMS = ["df_rank", "lt_rank", "cfr_rank", "mttr_rank"]
gmm_df = reg_df.dropna(subset=["mttr_p50_hours"]).copy().reset_index(drop=True)
X_gmm = StandardScaler().fit_transform(gmm_df[DIMS].values)
print(f"N={len(gmm_df)} MTTR-observed repos")
gmm_rows = []
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    for k in (1, 2, 3, 4):
        gm = GaussianMixture(n_components=k, covariance_type="full", n_init=20, random_state=42)
        labels = gm.fit_predict(X_gmm)
        bic = gm.bic(X_gmm)
        sil = silhouette_score(X_gmm, labels) if k > 1 else float("nan")
        sil_str = f"{sil:.3f}" if k > 1 else "n/a (undefined for k=1)"
        print(f"  k={k}  BIC={bic:,.1f}  Silhouette={sil_str}")
        gmm_rows.append({"k": k, "bic": round(bic, 1), "silhouette": sil if k > 1 else None})
pd.DataFrame(gmm_rows).to_csv(OUT_DIR / "sensitivity_gmm_k1.csv", index=False)
print("Interpretation: lower BIC is better. If k=1's BIC is close to or lower than")
print("k=2's, that's direct evidence the 2-component solution doesn't meaningfully")
print("improve on a single-population baseline -- strengthening (or undercutting)")
print("the 'weak support for sharply separated tiers' reading depending on the result.")


exclusion_rows = []


def fit_ols_dim(col, features, label, tag):
    X = sm.add_constant(pd.DataFrame(
        SimpleImputer(strategy="median").fit_transform(reg_df[features].astype(float)),
        columns=features))
    y = reg_df[col].fillna(reg_df[col].median())
    ols = sm.OLS(y, X).fit()
    print(f"\n{label}: R²={ols.rsquared:.4f}  adj-R²={ols.rsquared_adj:.4f}  "
          f"F={ols.fvalue:.2f}  p(F)={ols.f_pvalue:.4g}")
    sig = ols.pvalues.sort_values()
    top_predictor, top_p = None, None
    for f in sig.index:
        if f == "const":
            continue
        star = "***" if sig[f] < 0.001 else "**" if sig[f] < 0.01 else "*" if sig[f] < 0.05 else ""
        if star or sig[f] < 0.10:
            print(f"    {f:20s}  beta={ols.params[f]:+.4f}  p={sig[f]:.4g}  {star}")
        if top_predictor is None:
            top_predictor, top_p = f, sig[f]
    exclusion_rows.append({
        "tag": tag, "r2": round(ols.rsquared, 4), "adj_r2": round(ols.rsquared_adj, 4),
        "f_stat": round(ols.fvalue, 2), "p_f": ols.f_pvalue,
        "n_features": len(features), "top_predictor": top_predictor, "top_predictor_p": top_p,
    })
    return ols


print()
print("=" * 70)
print("2. Per-dimension OLS, Deploy Frequency -- WITH vs WITHOUT has_releases/release_regularity")
print("=" * 70)
fit_ols_dim("df_rank", FEATURES_FULL, "DF, full feature set (baseline, should match dissertation)",
            "df_full")
df_excl = [f for f in FEATURES_FULL if f not in ("has_releases", "release_regularity")]
fit_ols_dim("df_rank", df_excl, "DF, EXCLUDING has_releases/release_regularity", "df_excl")

print()
print("=" * 70)
print("3. Per-dimension OLS, Lead Time -- WITH vs WITHOUT lead_time_cv")
print("=" * 70)
fit_ols_dim("lt_rank", FEATURES_FULL, "LT, full feature set (baseline, should match dissertation)",
            "lt_full")
lt_excl = [f for f in FEATURES_FULL if f != "lead_time_cv"]
fit_ols_dim("lt_rank", lt_excl, "LT, EXCLUDING lead_time_cv", "lt_excl")

pd.DataFrame(exclusion_rows).to_csv(OUT_DIR / "sensitivity_predictor_exclusion.csv", index=False)
print("\nDone. Outputs: analyses/sensitivity_gmm_k1.csv, analyses/sensitivity_predictor_exclusion.csv")
