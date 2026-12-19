"""Re-run the three causal designs (ITS, TWFE, Callaway-Sant'Anna) restricted
to the pre-registered N=300 sample (D-69, Phase 3). Reviewer #18B: "the
authors should ... report the results of the causal analyses on the
pre-registered sample (N=300), not just those of the cross-sectional
comparison" -- sensitivity_300_vs_341.py already did this for the
cross-sectional battery; this extends it to the three designs with a
genuine comparison group or own-trend control, which that script did not
touch.

Reuses `scripts/repos_full.FULL_REPOS` (the frozen, approved N=300 list
already used by sensitivity_300_vs_341.py) and the identical model-fitting
calls already used and disclosed elsewhere in this dissertation:
  - ITS: the within-repository-demeaned OLS from
    scripts/compute_its_slope_significance.py (HC3 + repo-clustered SEs),
    restricted to FULL_REPOS before the its_eligible filter.
  - TWFE: the PanelOLS(entity_effects, time_effects, two-way-clustered SE)
    call from scripts/twfe_cs_slope_extension.py, restricted to FULL_REPOS.
  - Callaway-Sant'Anna: the ATTgt(cohort_column) call from the same script,
    restricted to FULL_REPOS -- LEVEL only; the slope's WLS-through-
    event-study-curve step is not re-run here (narrower scope, not
    attempted this pass).

Output: analyses/n300_its_results.csv, analyses/n300_twfe_results.csv,
        analyses/n300_cs_results.csv
"""
import sys
import warnings
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from linearmodels.panel import PanelOLS
from scipy.stats import norm

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from repos_full import FULL_REPOS  # noqa: E402

assert len(FULL_REPOS) == len(set(FULL_REPOS)) == 300
FULL_REPOS_SET = set(FULL_REPOS)

conn = duckdb.connect(str(ROOT / "data" / "warehouse.duckdb"), read_only=True)

OUTCOMES = [
    ("df_monthly", "Deployment Frequency", "releases/month"),
    ("lt_p50_hours", "Lead Time", "hours"),
    ("cfr_monthly", "Change Failure Rate", "fraction"),
    ("mttr_p50_hours", "MTTR", "hours"),
]

# ---------------------------------------------------------------- ITS ----
print("=== ITS, N=300 ===")
its_df = conn.execute("""
    SELECT repo_slug, month, df_monthly::BIGINT AS df_monthly, lt_p50_hours,
           cfr_monthly, mttr_p50_hours, treated, time_after,
           time_repo::BIGINT AS time_repo, its_eligible
    FROM mart_its_dataset ORDER BY repo_slug, month
""").df()
its_df = its_df[its_df["repo_slug"].isin(FULL_REPOS_SET)]
panel300 = its_df[its_df["its_eligible"].astype(bool)].copy()
print(f"ITS-eligible repos within N=300: {panel300['repo_slug'].nunique()} "
      f"(full-sample ItsN=49)")

its_rows = []
for col, label, unit in OUTCOMES:
    sub = panel300[["repo_slug", "time_repo", "treated", "time_after", col]].dropna(subset=[col]).copy()
    for var in ["time_repo", "treated", "time_after", col]:
        sub[f"{var}_dm"] = sub[var] - sub.groupby("repo_slug")[var].transform("mean")
    sub[col + "_dm"] += sub.groupby("repo_slug")[col].transform("mean")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        mod = smf.ols(f"{col}_dm ~ time_repo_dm + treated_dm + time_after_dm", data=sub)
        res_cl = mod.fit(cov_type="cluster", cov_kwds={"groups": sub["repo_slug"]})
    its_rows.append(dict(
        label=label, col=col, unit=unit,
        beta_level=res_cl.params["treated_dm"], se_level=res_cl.bse["treated_dm"],
        p_level=res_cl.pvalues["treated_dm"],
        beta_slope=res_cl.params["time_after_dm"], se_slope=res_cl.bse["time_after_dm"],
        p_slope=res_cl.pvalues["time_after_dm"],
        n_repos=sub["repo_slug"].nunique(), n_obs=len(sub),
    ))
    print(f"{label:<22} level={res_cl.params['treated_dm']:+.4f} (p={res_cl.pvalues['treated_dm']:.4f})  "
          f"slope={res_cl.params['time_after_dm']:+.4f} (p={res_cl.pvalues['time_after_dm']:.4f})")

pd.DataFrame(its_rows).to_csv(ROOT / "analyses" / "n300_its_results.csv", index=False)
print("Saved: analyses/n300_its_results.csv\n")

# --------------------------------------------------------------- TWFE ----
print("=== TWFE, N=300 ===")
twfe_panel = conn.execute("""
    SELECT j.repo_slug, j.month, j.month_abs,
           j.df_monthly, j.lt_p50_hours, j.cfr_monthly, j.mttr_p50_hours,
           a.adoption_date
    FROM mart_its_dataset j
    LEFT JOIN (SELECT repo_slug, (earliest_signal_month || '-01')::date AS adoption_date
               FROM mart_ai_adoption WHERE earliest_signal_month IS NOT NULL) a
    USING (repo_slug)
""").df()
twfe_panel = twfe_panel[twfe_panel["repo_slug"].isin(FULL_REPOS_SET)]
twfe_panel["month"] = pd.to_datetime(twfe_panel["month"])
twfe_panel["treated_repo"] = twfe_panel["adoption_date"].notna().astype(int)
twfe_panel["post"] = ((twfe_panel["adoption_date"].notna()) &
                       (twfe_panel["month"] >= twfe_panel["adoption_date"])).astype(int)
twfe_panel["did"] = twfe_panel["treated_repo"] * twfe_panel["post"]
twfe_panel["months_since"] = np.where(
    twfe_panel["post"] == 1,
    (twfe_panel["month"].dt.year - twfe_panel["adoption_date"].dt.year) * 12
    + (twfe_panel["month"].dt.month - twfe_panel["adoption_date"].dt.month),
    0,
)
twfe_panel["did_slope"] = twfe_panel["months_since"]
n_ever_treated_300 = twfe_panel.loc[twfe_panel["treated_repo"] == 1, "repo_slug"].nunique()
n_never_treated_300 = twfe_panel["repo_slug"].nunique() - n_ever_treated_300
print(f"N=300 panel: {n_ever_treated_300} ever-treated, {n_never_treated_300} never-treated "
      f"(full-sample: 180/161)")

twfe_indexed = twfe_panel.set_index(["repo_slug", "month_abs"])
twfe_rows = []
for col, label, unit in OUTCOMES:
    sub = twfe_indexed.dropna(subset=[col, "did", "did_slope"])
    mod = PanelOLS(sub[col], sub[["did", "did_slope"]], entity_effects=True, time_effects=True)
    res = mod.fit(cov_type="clustered", cluster_entity=True, cluster_time=True)
    twfe_rows.append(dict(
        label=label, col=col, unit=unit,
        beta_level=res.params["did"], se_level=res.std_errors["did"], p_level=res.pvalues["did"],
        beta_slope=res.params["did_slope"], se_slope=res.std_errors["did_slope"],
        p_slope=res.pvalues["did_slope"],
        n_entities=sub.index.get_level_values(0).nunique(), n_obs=len(sub),
    ))
    print(f"{label:<22} level={res.params['did']:+.4f} (p={res.pvalues['did']:.4f})  "
          f"slope={res.params['did_slope']:+.4f} (p={res.pvalues['did_slope']:.4f})")

pd.DataFrame(twfe_rows).to_csv(ROOT / "analyses" / "n300_twfe_results.csv", index=False)
print("Saved: analyses/n300_twfe_results.csv\n")

# --------------------------------------------------------- Callaway-Sant'Anna ----
print("=== Callaway-Sant'Anna, N=300 (level only) ===")
from differences import ATTgt  # noqa: E402

cs_panel = conn.execute("""
    SELECT j.repo_slug, j.month_abs,
           j.df_monthly, j.lt_p50_hours, j.cfr_monthly, j.mttr_p50_hours,
           a.adoption_date
    FROM mart_its_dataset j
    LEFT JOIN (SELECT repo_slug, (earliest_signal_month || '-01')::date AS adoption_date
               FROM mart_ai_adoption WHERE earliest_signal_month IS NOT NULL) a
    USING (repo_slug)
""").df()
cs_panel = cs_panel[cs_panel["repo_slug"].isin(FULL_REPOS_SET)]
cs_panel["cohort"] = np.where(
    cs_panel["adoption_date"].notna(),
    (pd.to_datetime(cs_panel["adoption_date"]).dt.year - 2021) * 12
    + (pd.to_datetime(cs_panel["adoption_date"]).dt.month - 1),
    np.nan,
)
cs_indexed = cs_panel.set_index(["repo_slug", "month_abs"])
Z_MDE = norm.ppf(1 - 0.05 / 2) + norm.ppf(0.8)

cs_rows = []
for col, label, unit in OUTCOMES:
    sub = cs_indexed[[col, "cohort"]].dropna(subset=[col])
    outcome_sd = sub[col].std()
    att_gt = ATTgt(data=sub, cohort_column="cohort")
    att_gt.fit(formula=col, control_group="never_treated", n_jobs=1, progress_bar=False)
    simple = att_gt.aggregate("simple")
    simple.columns = simple.columns.get_level_values(-1)
    att = float(simple["ATT"].iloc[0])
    se = float(simple["std_error"].iloc[0])
    p = 2 * (1 - norm.cdf(abs(att / se)))
    mde_native = se * Z_MDE
    cs_rows.append(dict(label=label, col=col, unit=unit, att=att, se=se, p=p,
                         mde_native=mde_native,
                         n_entities=sub.index.get_level_values(0).nunique(), n_obs=len(sub)))
    print(f"{label:<22} ATT={att:+.4f} (se={se:.4f}, p={p:.4f})")

pd.DataFrame(cs_rows).to_csv(ROOT / "analyses" / "n300_cs_results.csv", index=False)
print("Saved: analyses/n300_cs_results.csv")
