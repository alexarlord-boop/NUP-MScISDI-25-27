#!/usr/bin/env python3
"""
Supervisor-requested check (dissertation PDF p50): "a high-confidence-only
timing analysis would strengthen the paper." The heaviest of the 6 remaining
new-analysis items.

Real finding driving this: the ITS's adoption date for every repo
(raw.repo_metadata.ai_adoption_month, used throughout mart_its_dataset) is
MIN(adoption_month) across ALL matching signals regardless of tier
(scripts/detect_ai_signals.py: "ai_tier = min tier with any match; adoption =
earliest date" -- these are two SEPARATE aggregations over the same table,
not tied to each other). So a repo classified ai_tier=1 (it has >=1 Tier-1
signal somewhere) can still have its adoption MONTH set by an earlier Tier-2
signal (broad/low-confidence: coderabbit_body, copilot_body, devin_body --
only 3 of ~33 signal types are Tier-2). This re-derives a genuinely
Tier-1-only adoption month per repo (earliest Tier-1-tier signal only,
ignoring Tier-2 signals entirely) and reruns the same single-group ITS
(Bernal et al. 2017 segmented regression, repo fixed effects, HC3 SEs) used
in the main analysis (notebook cell 87 / mart_its_dataset.sql), restricted to
repos eligible under THIS timing. Read-only against the warehouse.
"""
import warnings
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import scipy.stats as st
import statsmodels.formula.api as smf

OUT_DIR = Path("analyses")
conn = duckdb.connect("data/warehouse.duckdb", read_only=True)

tier1_adopt = conn.execute("""
    select repo_slug,
           min(case when tier = 1 and match_count > 0 then adoption_month end) as tier1_month
    from raw.ai_signals
    group by 1
    having tier1_month is not null
""").df()
print(f"Repos with a datable Tier-1-only adoption month: {len(tier1_adopt)}")

# Compare against the current (possibly tier-2-contaminated) adoption month
current_adopt = conn.execute("""
    select repo_slug, ai_tier, ai_adoption_month
    from raw.repo_metadata where ai_tier = 1
""").df()
merged_check = current_adopt.merge(tier1_adopt, on="repo_slug", how="left")
# Restrict the mismatch comparison to repos that actually HAVE a datable Tier-1-only
# month -- a left-join NaN (no Tier-1-only date at all) is a different, separately-
# reported category (see Tier1DatableN/n_tier1_datable), not a "mismatch."
has_both = merged_check["tier1_month"].notna()
n_mismatch = int((merged_check.loc[has_both, "ai_adoption_month"]
                   != merged_check.loc[has_both, "tier1_month"]).sum())
print(f"Of {len(current_adopt)} ai_tier=1 repos, {int(has_both.sum())} have a datable "
      f"Tier-1-only month; of those, {n_mismatch} have a current adoption_month "
      f"that differs from (predates) their actual earliest Tier-1-only signal")

monthly = conn.execute("select * from int_monthly_dora").df()
monthly["month"] = pd.to_datetime(monthly["month"])

adopt = tier1_adopt.rename(columns={"tier1_month": "earliest_signal_month"}).copy()
adopt["adoption_date"] = pd.to_datetime(adopt["earliest_signal_month"] + "-01")

panel = monthly.merge(adopt[["repo_slug", "adoption_date"]], on="repo_slug", how="inner")
panel["treated"] = (panel["month"] >= panel["adoption_date"]).astype(int)
panel["time_after"] = np.where(
    panel["treated"] == 1,
    (panel["month"].dt.year - panel["adoption_date"].dt.year) * 12
    + (panel["month"].dt.month - panel["adoption_date"].dt.month),
    0,
)
panel["time_repo"] = panel.groupby("repo_slug")["month"].rank(method="dense").astype(int) - 1

elig = panel.groupby("repo_slug").agg(
    pre_months=("treated", lambda s: int((s == 0).sum())),
    post_months=("treated", lambda s: int((s == 1).sum())),
).reset_index()
elig["its_eligible"] = (elig["pre_months"] >= 12) & (elig["post_months"] >= 12)
eligible_repos = elig.loc[elig["its_eligible"], "repo_slug"]
print(f"\nTier-1-only ITS-eligible repos (>=12 pre, >=12 post): {len(eligible_repos)}")
print(f"(main analysis, all-tier adoption dates: 49 eligible repos, 2,756 repo-months)")

panel_elig = panel[panel["repo_slug"].isin(eligible_repos)].copy()
print(f"Repo-months in the Tier-1-only eligible panel: {len(panel_elig)}")

OUTCOMES = [("df_monthly", "Deployment Frequency", "releases/month"),
            ("lt_p50_hours", "Lead Time", "hours"),
            ("cfr_monthly", "Change Failure Rate", "fraction"),
            ("mttr_p50_hours", "MTTR", "hours")]

rows = []
for col, label, unit in OUTCOMES:
    sub = panel_elig[["repo_slug", "time_repo", "treated", "time_after", col]].dropna(subset=[col]).copy()
    if len(sub) < 20:
        print(f"  {label}: insufficient data (n={len(sub)})")
        continue
    for var in ["time_repo", "treated", "time_after", col]:
        sub[f"{var}_dm"] = sub[var] - sub.groupby("repo_slug")[var].transform("mean")
    sub[f"{col}_dm"] += sub.groupby("repo_slug")[col].transform("mean")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        mod = smf.ols(f"{col}_dm ~ time_repo_dm + treated_dm + time_after_dm", data=sub)
        res = mod.fit(cov_type="HC3")
        # D-65: repo-clustered SE/p for beta3 (slope), same method as D-56's
        # compute_its_slope_significance.py -- beta2 (level) is left HC3-only,
        # matching the scope of what was actually requested (Revision 2,
        # 14.11.2026: "re-run Tier-1 ITS sensitivity with repo-clustered SEs
        # for slope-change" -- slope only, not level).
        res_cl = mod.fit(cov_type="cluster", cov_kwds={"groups": sub["repo_slug"]})
    b2 = res.params["treated_dm"]
    se2 = res.bse["treated_dm"]
    p2 = res.pvalues["treated_dm"]
    ci_lo, ci_hi = res.conf_int().loc["treated_dm"]
    b3 = res.params["time_after_dm"]
    p3 = res.pvalues["time_after_dm"]
    se3_cl = res_cl.bse["time_after_dm"]
    p3_cl = res_cl.pvalues["time_after_dm"]
    # D-65 follow-up: with only 20-23 clusters (repos), statsmodels' default
    # cluster-robust p-value uses a normal/large-df t reference, which the
    # small-cluster-inference literature (Cameron & Miller 2015, "A
    # Practitioner's Guide to Cluster-Robust Inference") flags as potentially
    # anti-conservative below ~30-50 clusters. Re-checked against the more
    # conservative t(G-1) reference distribution they recommend for this
    # regime -- same point estimate and SE, just a wider critical value.
    n_clusters = sub["repo_slug"].nunique()
    t_stat = b3 / se3_cl
    p3_cl_tdist = float(2 * (1 - st.t.cdf(abs(t_stat), df=n_clusters - 1)))
    print(f"\n{label} (n={len(sub)} repo-months, {n_clusters} repos):")
    print(f"  beta2 (level) = {b2:+.4f} {unit}  [{ci_lo:.4f}, {ci_hi:.4f}]  p={p2:.4f}")
    print(f"  beta3 (slope) = {b3:+.4f}  p_hc3={p3:.4f}  p_clustered={p3_cl:.4f}"
          f"  p_clustered_tdist(G-1={n_clusters-1})={p3_cl_tdist:.4f}")
    rows.append({"outcome": label, "n_obs": len(sub), "n_repos": n_clusters,
                 "beta2": round(b2, 4), "beta2_ci_lo": round(ci_lo, 4), "beta2_ci_hi": round(ci_hi, 4),
                 "beta2_p": round(p2, 4), "beta3": round(b3, 4), "beta3_p": round(p3, 4),
                 "beta3_se_cl": round(se3_cl, 4), "beta3_p_cl": round(p3_cl, 4),
                 "beta3_p_cl_tdist": round(p3_cl_tdist, 4)})

results_df = pd.DataFrame(rows)
results_df.to_csv(OUT_DIR / "sensitivity_tier1_its_results.csv", index=False)

summary = pd.DataFrame([{
    "n_tier1_datable": len(tier1_adopt),
    "n_tier1_vs_current_month_mismatch": n_mismatch,
    "n_tier1_its_eligible": len(eligible_repos),
    "n_tier1_its_obs": len(panel_elig),
}])
summary.to_csv(OUT_DIR / "sensitivity_tier1_its_summary.csv", index=False)
print("\n=== Summary ===")
print(summary.to_string(index=False))

print("\nBonferroni alpha across 4 outcomes x 2 estimates (level+slope) = 0.05/8 = 0.00625"
      " (same combined family D-56 applied to the main model)")
for r in rows:
    flag = "SURVIVES 0.00625" if r["beta3_p_cl"] < 0.00625 else "ns at 0.00625"
    print(f"  {r['outcome']:22s} beta3_p_cl={r['beta3_p_cl']:.4f}  {flag}")

print("\nDone.")
