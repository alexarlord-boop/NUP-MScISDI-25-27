#!/usr/bin/env python3
"""
Supervisor-requested sensitivity check (Dr. Kakoulli, dissertation PDF p28):
"Could you provide the list and selection rationale for the 41 additional
repositories, then compare the principal findings for the original 300 and
the final 341?"

The 41 extension repos are exactly `sample341 - set(repos_full.FULL_REPOS)`
(confirmed: diff gives exactly 41, zero missing in the other direction).
FULL_REPOS is the frozen, approved-proposal N=300 list (2026-06-22).

This script does NOT touch the committed dbt models, the warehouse, or
claims.yaml. It re-derives mart_performance_index's own formula (percent_rank
per dimension computed only over non-null values, coalesce absent dims to
0.5, ntile(4) quartile tiers, composite = mean of the four dimension ranks)
by hand in SQL/pandas, restricted to the 300-repo population -- because those
ranks are computed RELATIVE TO THE SAMPLE, so simply filtering the existing
341-based mart_performance_index rows down to 300 would still carry 341-
relative ranks, not a genuine "what if N=300" recompute. Read-only against
data/warehouse.duckdb throughout.

Mirrors (not reimplements-differently) the exact modeling code in
analyses/dora_explorer.ipynb cells 22 (GMM), 27-28 (LASSO), 44 (cross-
sectional Mann-Whitney U) so the N=300 numbers are comparable on identical
methodology, not just a different dataset filter.
"""
import sys
import warnings
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy import stats as sp_stats
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LassoCV
from sklearn.mixture import GaussianMixture
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from repos_full import FULL_REPOS  # noqa: E402

DB_PATH = ROOT / "data" / "warehouse.duckdb"
OUT_DIR = ROOT / "analyses"

assert len(FULL_REPOS) == len(set(FULL_REPOS)) == 300

print("connecting...", flush=True)
conn = duckdb.connect(str(DB_PATH), read_only=True)
print("connected.", flush=True)

# repo slugs are fixed internal constants from repos_full.py, not user input --
# safe to inline directly rather than parameterize.
_escaped = [r.replace("'", "''") for r in FULL_REPOS]
REPO_LIST_SQL = "(" + ",".join(f"'{r}'" for r in _escaped) + ")"
conn.execute(f"CREATE TEMP VIEW sample300 AS SELECT repo_slug FROM (VALUES "
             + ",".join(f"('{r}')" for r in _escaped) + ") t(repo_slug)")
print("sample300 view created.", flush=True)

n_check = conn.execute("""
    SELECT count(*) FROM sample300 s JOIN mart_dora_proxies p USING (repo_slug)
""").fetchone()[0]
print(f"sample300 resolves against mart_dora_proxies: {n_check}/300 matched", flush=True)
assert n_check == 300, "FULL_REPOS doesn't fully resolve against the warehouse -- stop."

# ── 1. Recompute mart_performance_index's formula, restricted to the 300 ──────
perf300 = conn.execute("""
    with base as (
        select p.* from mart_dora_proxies p join sample300 s using (repo_slug)
    ),
    df_ranked as (
        select repo_slug, deployment_frequency, lead_time_p50_hours,
               change_failure_rate_proxy, mttr_p50_hours,
               percent_rank() over (order by deployment_frequency) as df_rank
        from base
    ),
    lt_ranked as (
        select repo_slug, percent_rank() over (order by lead_time_p50_hours desc) as lt_rank_raw
        from base where lead_time_p50_hours is not null
    ),
    cfr_ranked as (
        select repo_slug, percent_rank() over (order by change_failure_rate_proxy desc) as cfr_rank_raw
        from base where change_failure_rate_proxy is not null
    ),
    mttr_ranked as (
        select repo_slug, percent_rank() over (order by mttr_p50_hours desc) as mttr_rank_raw
        from base where mttr_p50_hours is not null
    ),
    scored as (
        select d.repo_slug, d.deployment_frequency, d.lead_time_p50_hours,
               d.change_failure_rate_proxy, d.mttr_p50_hours,
               d.df_rank,
               coalesce(lt.lt_rank_raw, 0.5)   as lt_rank,
               coalesce(c.cfr_rank_raw, 0.5)   as cfr_rank,
               coalesce(m.mttr_rank_raw, 0.5)  as mttr_rank,
               round((d.df_rank + coalesce(lt.lt_rank_raw,0.5)
                      + coalesce(c.cfr_rank_raw,0.5) + coalesce(m.mttr_rank_raw,0.5)) / 4.0, 4)
                 as composite_score
        from df_ranked d
        left join lt_ranked lt using (repo_slug)
        left join cfr_ranked c using (repo_slug)
        left join mttr_ranked m using (repo_slug)
    )
    select *,
        case ntile(4) over (order by composite_score, repo_slug)
            when 4 then 'Elite' when 3 then 'High' when 2 then 'Medium' else 'Low'
        end as performance_tier
    from scored
    order by composite_score desc, repo_slug
""").df()

print(f"\n=== Composite score, N=300 ===")
print(f"mean={perf300.composite_score.mean():.4f}  sd={perf300.composite_score.std():.4f}  "
      f"range={perf300.composite_score.min():.2f}--{perf300.composite_score.max():.2f}")
print(f"(N=341 committed: mean=0.44  sd=0.1316  range=0.10--0.79)")
perf300.to_csv(OUT_DIR / "sensitivity_300_composite.csv", index=False)

# ── 2. AI-signal adoption rate, 300 only ──────────────────────────────────────
ai300 = conn.execute("""
    select r.repo_slug, r.ai_tier from raw.repo_metadata r join sample300 s using (repo_slug)
""").df()
n_ai300 = ai300["ai_tier"].notna().sum()
print(f"\n=== AI adoption, N=300 ===")
print(f"{n_ai300}/300 = {100*n_ai300/300:.1f}%  (N=341 committed: 181/341 = 53.1%; "
      f"41-extension alone: 29/41 = 70.7%)")

# ── 3. Cross-sectional Mann-Whitney U (mirrors notebook cell 44) ─────────────
mwu_in = perf300.merge(ai300, on="repo_slug")
mwu_in["has_ai"] = mwu_in["ai_tier"].notna()
OUTCOMES = [("composite_score", "Composite score"), ("df_rank", "Deploy Freq rank"),
            ("lt_rank", "Lead Time rank"), ("cfr_rank", "Change Failure rank"),
            ("mttr_rank", "MTTR rank")]
ALPHA_BONF = 0.05 / len(OUTCOMES)
rows = []
for col, label in OUTCOMES:
    a = mwu_in.loc[mwu_in.has_ai, col].dropna().values
    b = mwu_in.loc[~mwu_in.has_ai, col].dropna().values
    u, p = sp_stats.mannwhitneyu(a, b, alternative="two-sided")
    r_rb = 1 - (2 * u) / (len(a) * len(b))
    sig = "**" if p < ALPHA_BONF else "*" if p < 0.05 else "ns"
    rows.append({"Outcome": label, "p": round(p, 4), "r_rb": round(r_rb, 3), "sig": sig,
                 "n_ai": len(a), "n_non": len(b)})
mwu300 = pd.DataFrame(rows)
print(f"\n=== Mann-Whitney U, N=300 (Bonferroni alpha={ALPHA_BONF:.4f}) ===")
print(mwu300.to_string(index=False))
print("\n(N=341 committed: Composite p=0.0274 r=-0.138 [sig, not Bonf]; "
      "DF p<0.0001 r=-0.370 [Bonf-sig]; CFR p<0.0001 r=+0.375 [Bonf-sig]; "
      "MTTR p=0.4981 [ns])")
mwu300.to_csv(OUT_DIR / "sensitivity_300_mannwhitney.csv", index=False)

# ── 4. GMM (mirrors notebook cell 22) ─────────────────────────────────────────
gmm_df = perf300.dropna(subset=["mttr_p50_hours"]).copy().reset_index(drop=True)
DIMS = ["df_rank", "lt_rank", "cfr_rank", "mttr_rank"]
X = StandardScaler().fit_transform(gmm_df[DIMS].values)
print(f"\n=== GMM, N={len(gmm_df)} MTTR-observed repos (N=341 committed: n=237) ===")
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    for k in (2, 3, 4):
        gm = GaussianMixture(n_components=k, covariance_type="full", n_init=20, random_state=42)
        labels = gm.fit_predict(X)
        bic = gm.bic(X)
        sil = silhouette_score(X, labels) if k > 1 else float("nan")
        print(f"  k={k}  BIC={bic:,.1f}  Silhouette={sil:.3f}")
        if k == 2:
            gmm_df["gmm_label_300"] = np.where(
                gmm_df.groupby(labels)["composite_score"].transform("mean")
                == gmm_df.groupby(labels)["composite_score"].transform("mean").max(),
                "Higher", "Lower")
print("(N=341 committed: Silhouette=0.149 at k=2, split 124/113, means 0.47 vs 0.42)")
gmm_df.to_csv(OUT_DIR / "sensitivity_300_gmm.csv", index=False)

# ── 5. LASSO (mirrors notebook cells 27-28) ──────────────────────────────────
feat300 = conn.execute("""
    select f.repo_slug, f.repo_age_months, f.contributor_count, f.log_contributors,
           f.lang_purity, f.pr_velocity, f.lead_time_cv, f.release_regularity, f.bug_rate,
           cast(f.has_releases as integer) as has_releases
    from mart_predictor_features f join sample300 s using (repo_slug)
""").df()
meta300 = conn.execute("""
    select m.repo_slug, m.ecosystem, m.log_stars, m.log_forks, m.external_tracker
    from stg_repo_metadata m join sample300 s using (repo_slug)
""").df()
extra300 = conn.execute("""
    with monthly_pr as (
        select pr.repo_slug, date_trunc('month', pr.merged_at::timestamp) as month, count(*) as n_prs
        from raw.pull_requests pr join sample300 s using (repo_slug)
        where pr.merged_at is not null group by 1, 2
    ),
    pvc as (
        select repo_slug,
               case when avg(n_prs) > 0 and count(*) >= 3
                    then round(stddev(n_prs) / avg(n_prs), 4) else null end as pr_volume_cv
        from monthly_pr group by 1
    ),
    rtp as (
        select p.repo_slug, round(p.total_releases::double / nullif(p.total_prs, 0), 4) as release_to_pr_ratio
        from mart_dora_proxies p join sample300 s using (repo_slug)
    )
    select s.repo_slug, pvc.pr_volume_cv, rtp.release_to_pr_ratio
    from sample300 s left join pvc using (repo_slug) left join rtp using (repo_slug)
""").df()

reg300 = (perf300[["repo_slug", "composite_score", "performance_tier"]]
          .merge(meta300, on="repo_slug", how="left")
          .merge(feat300, on="repo_slug", how="left")
          .merge(extra300, on="repo_slug", how="left"))
ECOSYSTEMS = ["Java", "JavaScript", "Python", "Rust", "TypeScript"]
for eco in ECOSYSTEMS:
    reg300[f"eco_{eco}"] = (reg300["ecosystem"] == eco).astype(float)
reg300["external_tracker"] = reg300["external_tracker"].astype(float)
ECO_FEATS = [f"eco_{e}" for e in ECOSYSTEMS]
STRUCT_FEATS = ["log_contributors", "repo_age_months", "log_stars", "log_forks", "lang_purity"]
BEHAV_FEATS = ["pr_velocity", "lead_time_cv", "release_regularity", "bug_rate", "has_releases",
               "pr_volume_cv", "release_to_pr_ratio"]
OTHER_FEATS = ["external_tracker"]
FEATURES = ECO_FEATS + STRUCT_FEATS + BEHAV_FEATS + OTHER_FEATS

X_raw = reg300[FEATURES].values.astype(float)
y_cont = reg300["composite_score"].values
X_imp = SimpleImputer(strategy="median").fit_transform(X_raw)
X_scaled = StandardScaler().fit_transform(X_imp)

print(f"\n=== LASSO, N={len(reg300)} (N=341 committed: alpha=0.00646, 10/18 selected) ===")
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    lasso = LassoCV(cv=5, max_iter=10000, random_state=42)
    lasso.fit(X_scaled, y_cont)
coef_df = pd.DataFrame({"feature": FEATURES, "lasso_coef": lasso.coef_,
                        "selected": lasso.coef_ != 0}).sort_values("lasso_coef", ascending=False)
print(f"Optimal alpha: {lasso.alpha_:.5f}")
print(f"Selected {coef_df['selected'].sum()} / {len(FEATURES)} predictors:")
print(coef_df.to_string(index=False))
coef_df.to_csv(OUT_DIR / "sensitivity_300_lasso.csv", index=False)

# ── 6. One-row summary for claims.yaml check: {type: row_value} verification ──
summary = pd.DataFrame([{
    "composite_mean_300":  round(perf300.composite_score.mean(), 4),
    "composite_sd_300":    round(perf300.composite_score.std(), 4),
    "composite_min_300":   round(perf300.composite_score.min(), 2),
    "composite_max_300":   round(perf300.composite_score.max(), 2),
    "ai_rate_pct_300":     round(100 * n_ai300 / 300, 1),
    "mwu_composite_p_300": float(mwu300.loc[mwu300.Outcome == "Composite score", "p"].iloc[0]),
    "mwu_df_p_300":        float(mwu300.loc[mwu300.Outcome == "Deploy Freq rank", "p"].iloc[0]),
    "mwu_lt_p_300":        float(mwu300.loc[mwu300.Outcome == "Lead Time rank", "p"].iloc[0]),
    "mwu_cfr_p_300":       float(mwu300.loc[mwu300.Outcome == "Change Failure rank", "p"].iloc[0]),
    "mwu_mttr_p_300":      float(mwu300.loc[mwu300.Outcome == "MTTR rank", "p"].iloc[0]),
    "gmm_n_300":           len(gmm_df),
    "gmm_silhouette_k2_300": None,  # filled below
    "lasso_alpha_300":     round(float(lasso.alpha_), 5),
    "lasso_n_selected_300": int(coef_df["selected"].sum()),
}])
# re-fit k=2 alone to grab its silhouette precisely for the summary row
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    gm2 = GaussianMixture(n_components=2, covariance_type="full", n_init=20, random_state=42)
    labels2 = gm2.fit_predict(X)
    summary.loc[0, "gmm_silhouette_k2_300"] = round(silhouette_score(X, labels2), 3)
summary.to_csv(OUT_DIR / "sensitivity_300_summary.csv", index=False)
print("\n=== One-row summary written to sensitivity_300_summary.csv ===")
print(summary.to_string(index=False))

print("\nDone. Outputs under analyses/sensitivity_300_*.csv")
