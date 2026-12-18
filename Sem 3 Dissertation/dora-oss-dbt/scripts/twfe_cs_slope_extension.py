"""D-66 (proposed): extend the TWFE (D-47) and Callaway-Sant'Anna (D-48)
comparison-group designs to estimate a post-adoption SLOPE term, not just a
level ATT. Mirrors the ITS's beta2 (level) / beta3 (slope) decomposition,
now with a genuine comparison group differencing out calendar-time shocks.

TWFE slope: adds `did_slope` = months-since-adoption for treated-post rows,
0 otherwise (same convention as dbt's mart_its_dataset.time_after), as a
second regressor alongside the existing `did` level dummy. Two-way
clustered SE (same as D-47's level-only fit).

CS-DiD slope: re-uses the already-computed, already-verified event-study
curve (analyses/cs_event_study.csv, window [-12,+11]) rather than re-fitting
ATTgt. Fits a weighted least-squares trend line (weights = 1/se^2) through
the POST-period (relative_period >= 0) ATT(e) points per outcome; the
WLS slope coefficient is the CS-DiD analogue of beta3.

Outputs: analyses/twfe_slope_results.csv, analyses/cs_slope_results.csv.
"""
import duckdb
import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS
from scipy.stats import norm

conn = duckdb.connect("data/warehouse.duckdb", read_only=True)

OUTCOMES = [
    ("df_monthly", "Deployment Frequency", "releases/month"),
    ("lt_p50_hours", "Lead Time", "hours"),
    ("cfr_monthly", "Change Failure Rate", "fraction"),
    ("mttr_p50_hours", "MTTR", "hours"),
]

# ---------------------------------------------------------------- TWFE ----
panel = conn.execute("""
    SELECT j.repo_slug, j.month, j.month_abs,
           j.df_monthly, j.lt_p50_hours, j.cfr_monthly, j.mttr_p50_hours,
           a.adoption_date
    FROM mart_its_dataset j
    LEFT JOIN (SELECT repo_slug, (earliest_signal_month || '-01')::date AS adoption_date
               FROM mart_ai_adoption WHERE earliest_signal_month IS NOT NULL) a
    USING (repo_slug)
""").df()
panel["month"] = pd.to_datetime(panel["month"])
panel["treated_repo"] = panel["adoption_date"].notna().astype(int)
panel["post"] = ((panel["adoption_date"].notna()) & (panel["month"] >= panel["adoption_date"])).astype(int)
panel["did"] = panel["treated_repo"] * panel["post"]
# months-since-adoption for post rows, 0 otherwise -- same convention as
# dbt's mart_its_dataset.time_after (date_diff('month', adoption_date, month)).
panel["months_since"] = np.where(
    panel["post"] == 1,
    (panel["month"].dt.year - panel["adoption_date"].dt.year) * 12
    + (panel["month"].dt.month - panel["adoption_date"].dt.month),
    0,
)
panel["did_slope"] = panel["months_since"]

indexed = panel.set_index(["repo_slug", "month_abs"])

twfe_rows = []
print("=== TWFE level+slope (two-way clustered SE) ===")
for col, label, unit in OUTCOMES:
    sub = indexed.dropna(subset=[col, "did", "did_slope"])
    mod = PanelOLS(sub[col], sub[["did", "did_slope"]], entity_effects=True, time_effects=True)
    res = mod.fit(cov_type="clustered", cluster_entity=True, cluster_time=True)
    b2, se2, p2 = res.params["did"], res.std_errors["did"], res.pvalues["did"]
    b3, se3, p3 = res.params["did_slope"], res.std_errors["did_slope"], res.pvalues["did_slope"]
    ci3 = res.conf_int().loc["did_slope"]
    n_entities = sub.index.get_level_values(0).nunique()
    twfe_rows.append(dict(
        label=label, col=col, unit=unit,
        beta_level=b2, se_level=se2, p_level=p2,
        beta_slope=b3, se_slope=se3, p_slope=p3,
        ci_slope_lo=ci3.iloc[0], ci_slope_hi=ci3.iloc[1],
        n_entities=n_entities, n_obs=len(sub),
    ))
    print(f"{label:<22} level={b2:+.4f} (p={p2:.4f})  slope={b3:+.4f}/mo (se={se3:.4f}, p={p3:.4f}) "
          f"[{ci3.iloc[0]:+.4f},{ci3.iloc[1]:+.4f}]  n_repos={n_entities} n_obs={len(sub)}")

twfe_df = pd.DataFrame(twfe_rows)
twfe_df.to_csv("analyses/twfe_slope_results.csv", index=False)
print("Saved: analyses/twfe_slope_results.csv\n")

# -------------------------------------------------------------- CS-DiD ----
event = pd.read_csv("analyses/cs_event_study.csv")
cs_rows = []
print("=== CS-DiD slope (WLS trend through post-period event-study curve) ===")
for col, label, unit in OUTCOMES:
    sub = event[(event["col"] == col) & (event["relative_period"] >= 0)].dropna(subset=["att", "se"]).copy()
    sub = sub[sub["se"] > 0]
    w = 1.0 / (sub["se"] ** 2)
    X = np.column_stack([np.ones(len(sub)), sub["relative_period"].to_numpy()])
    y = sub["att"].to_numpy()
    W = np.diag(w.to_numpy())
    XtWX = X.T @ W @ X
    XtWX_inv = np.linalg.inv(XtWX)
    beta = XtWX_inv @ X.T @ W @ y
    # WLS covariance under the posited event-study SEs (treats se(e) as known,
    # same "known-variance" assumption the inverse-variance weighting itself makes).
    cov = XtWX_inv
    se_slope = np.sqrt(cov[1, 1])
    b_slope = beta[1]
    p_slope = 2 * (1 - norm.cdf(abs(b_slope / se_slope)))
    ci_lo, ci_hi = b_slope - 1.96 * se_slope, b_slope + 1.96 * se_slope
    cs_rows.append(dict(
        label=label, col=col, unit=unit,
        beta_slope=b_slope, se_slope=se_slope, p_slope=p_slope,
        ci_slope_lo=ci_lo, ci_slope_hi=ci_hi, n_points=len(sub),
    ))
    print(f"{label:<22} slope={b_slope:+.4f}/mo (se={se_slope:.4f}, p={p_slope:.4f}) "
          f"[{ci_lo:+.4f},{ci_hi:+.4f}]  n_event_periods={len(sub)}")

cs_df = pd.DataFrame(cs_rows)
cs_df.to_csv("analyses/cs_slope_results.csv", index=False)
print("Saved: analyses/cs_slope_results.csv\n")

# -------------------------------------------------- Multiple-testing check ----
# 4 outcomes x 2 estimates (level + slope) per design, same family D-56/D-65
# applied throughout this dissertation.
alpha_adj = 0.05 / 8
print(f"=== Bonferroni check (alpha={alpha_adj:.5f}, 4 outcomes x 2 estimates) ===")
twfe_level = pd.read_csv("analyses/twfe_did_results.csv")
cs_level = pd.read_csv("analyses/cs_did_results.csv")
print("TWFE:")
for _, r in twfe_level.iterrows():
    print(f"  {r['label']:<22} level  p={r['p']:.4f}  {'SURVIVES' if r['p'] < alpha_adj else 'ns'}")
for _, r in twfe_df.iterrows():
    print(f"  {r['label']:<22} slope  p={r['p_slope']:.4f}  {'SURVIVES' if r['p_slope'] < alpha_adj else 'ns'}")
print("CS-DiD:")
for _, r in cs_level.iterrows():
    print(f"  {r['label']:<22} level  p={r['p']:.4f}  {'SURVIVES' if r['p'] < alpha_adj else 'ns'}")
for _, r in cs_df.iterrows():
    print(f"  {r['label']:<22} slope  p={r['p_slope']:.4f}  {'SURVIVES' if r['p_slope'] < alpha_adj else 'ns'}")

print("\nDone.")
