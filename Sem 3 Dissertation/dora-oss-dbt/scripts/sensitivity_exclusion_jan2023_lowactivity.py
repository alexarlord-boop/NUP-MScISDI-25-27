#!/usr/bin/env python3
"""
Supervisor-requested sensitivity check (dissertation PDF p29): "Please apply
a sensitivity analysis excluding repositories that do not satisfy the stated
entry date and activity criteria. Explain whether the conclusions change,
rather than relying only on disclosure of the exceptions."

Distinct from D-49 (sensitivity_300_vs_341.py), which excludes the 41-repo
sample EXTENSION as a whole. This excludes exactly the repositories that
violate the two retention criteria named in Section 3.4 ("Sample"):
  (a) created on/after 2023-01-01 (the stated availability cutoff) -- 41 repos,
      NOT the same 41 as the extension (only 15 of these 41 come from the
      extension; the other 26 are in the original, approved 300).
  (b) fewer than 5 merged PRs in the 2023-2024 primary window -- 22 repos.
These sets overlap by 3 repos (juggleim/im-server, tadata-org/fastapi_mcp,
trailbaseio/trailbase), giving 60 unique repos to exclude, N=281 remaining.

Same recomputation discipline as D-49: ranks/composite score are relative to
the sample, so this rebuilds mart_performance_index's own formula from
mart_dora_proxies restricted to the 281-repo population, rather than
filtering the existing 341-based ranks. Read-only against the warehouse.
"""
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

OUT_DIR = Path("analyses")
conn = duckdb.connect("data/warehouse.duckdb", read_only=True)
ANCHORS = ["angular/angular", "kubernetes/kubernetes", "tensorflow/tensorflow", "microsoft/vscode"]
anchors_sql = ",".join(f"'{a}'" for a in ANCHORS)

jan2023 = set(conn.execute(f"""
    select repo_slug from raw.repo_metadata
    where created_at_repo >= '2023-01-01' and repo_slug not in ({anchors_sql})
""").df()["repo_slug"])
lowact = set(conn.execute("select repo_slug from mart_dora_proxies where total_prs < 5").df()["repo_slug"])
exclude = jan2023 | lowact
print(f"Jan-2023 violators: {len(jan2023)} | low-activity: {len(lowact)} | "
      f"overlap: {len(jan2023 & lowact)} | union excluded: {len(exclude)}")

_esc = [r.replace("'", "''") for r in exclude]
conn.execute("CREATE TEMP VIEW excluded281 AS SELECT repo_slug FROM (VALUES "
             + ",".join(f"('{r}')" for r in _esc) + ") t(repo_slug)")
n_remaining = conn.execute("""
    select count(*) from mart_dora_proxies p
    where p.repo_slug not in (select repo_slug from excluded281)
""").fetchone()[0]
print(f"Remaining sample: {n_remaining}")

# ── Recompute mart_performance_index's formula on the 281-repo population ────
perf = conn.execute("""
    with base as (
        select p.* from mart_dora_proxies p
        where p.repo_slug not in (select repo_slug from excluded281)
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
               d.change_failure_rate_proxy, d.mttr_p50_hours, d.df_rank,
               coalesce(lt.lt_rank_raw, 0.5)  as lt_rank,
               coalesce(c.cfr_rank_raw, 0.5)  as cfr_rank,
               coalesce(m.mttr_rank_raw, 0.5) as mttr_rank,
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

print(f"\n=== Composite score, N={len(perf)} (excl. Jan-2023/low-activity) ===")
print(f"mean={perf.composite_score.mean():.4f}  sd={perf.composite_score.std():.4f}  "
      f"range={perf.composite_score.min():.2f}--{perf.composite_score.max():.2f}")
print("(N=341 committed: mean=0.44  sd=0.1316  range=0.10--0.79)")
perf.to_csv(OUT_DIR / "sensitivity_excl_composite.csv", index=False)

ai = conn.execute(f"""
    select r.repo_slug, r.ai_tier from raw.repo_metadata r
    where r.repo_slug not in (select repo_slug from excluded281)
      and r.repo_slug not in ({anchors_sql})
""").df()
n_ai = ai["ai_tier"].notna().sum()
print(f"\n=== AI adoption, N={len(ai)} ===")
print(f"{n_ai}/{len(ai)} = {100*n_ai/len(ai):.1f}%  (N=341 committed: 181/341 = 53.1%)")

mwu_in = perf.merge(ai, on="repo_slug")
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
mwu = pd.DataFrame(rows)
print(f"\n=== Mann-Whitney U, N={len(perf)} (Bonferroni alpha={ALPHA_BONF:.4f}) ===")
print(mwu.to_string(index=False))
print("(N=341 committed: Composite p=0.0274; DF p<0.0001; LT p=0.8558; "
      "CFR p<0.0001; MTTR p=0.4981)")
mwu.to_csv(OUT_DIR / "sensitivity_excl_mannwhitney.csv", index=False)

# ── GMM ───────────────────────────────────────────────────────────────────────
DIMS = ["df_rank", "lt_rank", "cfr_rank", "mttr_rank"]
gmm_df = perf.dropna(subset=["mttr_p50_hours"]).copy().reset_index(drop=True)
X = StandardScaler().fit_transform(gmm_df[DIMS].values)
print(f"\n=== GMM, N={len(gmm_df)} MTTR-observed (N=341 committed: n=237) ===")
best_sil_k2 = None
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    for k in (2, 3, 4):
        gm = GaussianMixture(n_components=k, covariance_type="full", n_init=20, random_state=42)
        labels = gm.fit_predict(X)
        bic = gm.bic(X)
        sil = silhouette_score(X, labels)
        print(f"  k={k}  BIC={bic:,.1f}  Silhouette={sil:.3f}")
        if k == 2:
            best_sil_k2 = sil
print("(N=341 committed: Silhouette=0.149 at k=2)")

# ── LASSO ─────────────────────────────────────────────────────────────────────
feat = conn.execute("""
    select f.repo_slug, f.repo_age_months, f.contributor_count, f.log_contributors,
           f.lang_purity, f.pr_velocity, f.lead_time_cv, f.release_regularity, f.bug_rate,
           cast(f.has_releases as integer) as has_releases
    from mart_predictor_features f
    where f.repo_slug not in (select repo_slug from excluded281)
""").df()
meta = conn.execute("""
    select m.repo_slug, m.ecosystem, m.log_stars, m.log_forks, m.external_tracker
    from stg_repo_metadata m
    where m.repo_slug not in (select repo_slug from excluded281)
""").df()
extra = conn.execute("""
    with monthly_pr as (
        select pr.repo_slug, date_trunc('month', pr.merged_at::timestamp) as month, count(*) as n_prs
        from raw.pull_requests pr
        where pr.merged_at is not null
          and pr.repo_slug not in (select repo_slug from excluded281)
        group by 1, 2
    ),
    pvc as (
        select repo_slug,
               case when avg(n_prs) > 0 and count(*) >= 3
                    then round(stddev(n_prs) / avg(n_prs), 4) else null end as pr_volume_cv
        from monthly_pr group by 1
    ),
    rtp as (
        select p.repo_slug, round(p.total_releases::double / nullif(p.total_prs, 0), 4) as release_to_pr_ratio
        from mart_dora_proxies p
        where p.repo_slug not in (select repo_slug from excluded281)
    )
    select coalesce(pvc.repo_slug, rtp.repo_slug) as repo_slug, pvc.pr_volume_cv, rtp.release_to_pr_ratio
    from pvc full outer join rtp using (repo_slug)
""").df()

reg = (perf[["repo_slug", "composite_score", "performance_tier"]]
       .merge(meta, on="repo_slug", how="left")
       .merge(feat, on="repo_slug", how="left")
       .merge(extra, on="repo_slug", how="left"))
ECOSYSTEMS = ["Java", "JavaScript", "Python", "Rust", "TypeScript"]
for eco in ECOSYSTEMS:
    reg[f"eco_{eco}"] = (reg["ecosystem"] == eco).astype(float)
reg["external_tracker"] = reg["external_tracker"].astype(float)
FEATURES = ([f"eco_{e}" for e in ECOSYSTEMS]
            + ["log_contributors", "repo_age_months", "log_stars", "log_forks", "lang_purity"]
            + ["pr_velocity", "lead_time_cv", "release_regularity", "bug_rate", "has_releases",
               "pr_volume_cv", "release_to_pr_ratio"]
            + ["external_tracker"])
X_imp = SimpleImputer(strategy="median").fit_transform(reg[FEATURES].values.astype(float))
X_scaled = StandardScaler().fit_transform(X_imp)
print(f"\n=== LASSO, N={len(reg)} (N=341 committed: alpha=0.00646, 10/18 selected) ===")
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    lasso = LassoCV(cv=5, max_iter=10000, random_state=42)
    lasso.fit(X_scaled, reg["composite_score"].values)
n_selected = int((lasso.coef_ != 0).sum())
print(f"Optimal alpha: {lasso.alpha_:.5f}  Selected {n_selected}/{len(FEATURES)}")
coef_df = pd.DataFrame({"feature": FEATURES, "lasso_coef": lasso.coef_}).sort_values(
    "lasso_coef", key=abs, ascending=False)
print(coef_df.to_string(index=False))
# Sanity: show the CV alpha path to confirm this isn't a degenerate/unconverged fit.
print(f"alphas tried: {len(lasso.alphas_)}  mse at chosen alpha: "
      f"{lasso.mse_path_[np.argmin(np.abs(lasso.alphas_ - lasso.alpha_))].mean():.5f}")
coef_df.to_csv(OUT_DIR / "sensitivity_excl_lasso.csv", index=False)

summary = pd.DataFrame([{
    "n_excluded": len(exclude), "n_remaining": len(perf),
    "composite_mean": round(perf.composite_score.mean(), 4),
    "ai_rate_pct": round(100 * n_ai / len(ai), 1),
    "mwu_composite_p": float(mwu.loc[mwu.Outcome == "Composite score", "p"].iloc[0]),
    "mwu_df_p": float(mwu.loc[mwu.Outcome == "Deploy Freq rank", "p"].iloc[0]),
    "mwu_lt_p": float(mwu.loc[mwu.Outcome == "Lead Time rank", "p"].iloc[0]),
    "mwu_cfr_p": float(mwu.loc[mwu.Outcome == "Change Failure rank", "p"].iloc[0]),
    "mwu_mttr_p": float(mwu.loc[mwu.Outcome == "MTTR rank", "p"].iloc[0]),
    "gmm_n": len(gmm_df), "gmm_silhouette_k2": round(best_sil_k2, 3),
    "lasso_alpha": round(float(lasso.alpha_), 5), "lasso_n_selected": n_selected,
}])
summary.to_csv(OUT_DIR / "sensitivity_excl_summary.csv", index=False)
print("\n=== Summary ===")
print(summary.to_string(index=False))
print("\nDone.")
