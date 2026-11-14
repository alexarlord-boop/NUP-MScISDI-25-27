"""Persist the ITS slope-change (beta3) significance that dora_explorer.ipynb's
main ITS cell (§27) already computes internally but never prints or saves.

Supervisor-simulated review (2026-11-14) caught that the abstract's "no
significant level or slope change on any dimension" claim was never actually
checked for the slope term -- only beta2 (level) was ever registered. Re-runs
the identical within-repository-demeaned OLS already in the notebook, adding
HC3 and repository-clustered SEs/p-values for beta3 (slope), matching the
level-change analysis's existing dual-SE convention.
"""

import duckdb
import pandas as pd
import statsmodels.formula.api as smf
import warnings

conn = duckdb.connect("data/warehouse.duckdb", read_only=True)
its_df = conn.execute("""
    SELECT repo_slug, month, df_monthly::BIGINT AS df_monthly, lt_p50_hours,
           cfr_monthly, mttr_p50_hours, treated, time_after,
           time_repo::BIGINT AS time_repo, its_eligible
    FROM mart_its_dataset ORDER BY repo_slug, month
""").df()

OUTCOMES = [
    ("df_monthly", "Deployment Frequency"),
    ("lt_p50_hours", "Lead Time"),
    ("cfr_monthly", "Change Failure Rate"),
    ("mttr_p50_hours", "MTTR"),
]

panel = its_df[its_df["its_eligible"].astype(bool)].copy()
rows = []
for col, label in OUTCOMES:
    sub = panel[["repo_slug", "time_repo", "treated", "time_after", col]].dropna(subset=[col]).copy()
    for var in ["time_repo", "treated", "time_after", col]:
        sub[f"{var}_dm"] = sub[var] - sub.groupby("repo_slug")[var].transform("mean")
    sub[col + "_dm"] += sub.groupby("repo_slug")[col].transform("mean")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        mod = smf.ols(f"{col}_dm ~ time_repo_dm + treated_dm + time_after_dm", data=sub)
        res_hc3 = mod.fit(cov_type="HC3")
        res_cl = mod.fit(cov_type="cluster", cov_kwds={"groups": sub["repo_slug"]})
    rows.append({
        "label": label, "col": col,
        "b3": res_hc3.params["time_after_dm"],
        "se_hc3_b3": res_hc3.bse["time_after_dm"],
        "se_cl_b3": res_cl.bse["time_after_dm"],
        "p_hc3_b3": res_hc3.pvalues["time_after_dm"],
        "p_cl_b3": res_cl.pvalues["time_after_dm"],
        "n_repos": sub["repo_slug"].nunique(), "n_obs": len(sub),
    })

out = pd.DataFrame(rows)
out.to_csv("analyses/its_slope_significance.csv", index=False)
print(out.to_string(index=False))
print("\nBonferroni alpha across 4 outcomes x 2 estimates (level+slope) = 0.05/8 = 0.00625")
for r in rows:
    flag = "SURVIVES 0.00625" if r["p_cl_b3"] < 0.00625 else "ns at 0.00625"
    print(f"  {r['label']:22s} p_cl_b3={r['p_cl_b3']:.4f}  {flag}")
