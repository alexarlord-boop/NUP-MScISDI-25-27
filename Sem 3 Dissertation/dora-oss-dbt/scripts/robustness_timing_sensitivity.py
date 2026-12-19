"""Adoption-date timing sensitivity (D-69 Phase 3): reviewer #18B's
"the adoption date coincides with the first visible artefact and likely
follows actual usage. Sensitivity analyses to shifts of +1/-1 and
+2/-2 months ... are needed." This shifts every ever-treated repository's
adoption_date by {-2,-1,+1,+2} months and re-runs the TWFE level+slope fit
(scripts/twfe_cs_slope_extension.py's own PanelOLS call, unmodified) on
each shifted panel, to see whether the headline conclusion (no Bonferroni
survivor) is sensitive to small errors in the detected adoption month.

ITS and CS-DiD are not re-run under every shift here (scope: TWFE is the
design most directly comparable across shifts since it needs no cohort
reassignment, just a shifted `post` indicator) -- a narrower check than a
full ±1/±2 re-run of all three designs, disclosed as such.

Output: analyses/timing_sensitivity_results.csv
"""
import duckdb
import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS

conn = duckdb.connect("data/warehouse.duckdb", read_only=True)

OUTCOMES = [
    ("df_monthly", "Deployment Frequency", "releases/month"),
    ("lt_p50_hours", "Lead Time", "hours"),
    ("cfr_monthly", "Change Failure Rate", "fraction"),
    ("mttr_p50_hours", "MTTR", "hours"),
]

base_panel = conn.execute("""
    SELECT j.repo_slug, j.month, j.month_abs,
           j.df_monthly, j.lt_p50_hours, j.cfr_monthly, j.mttr_p50_hours,
           a.adoption_date
    FROM mart_its_dataset j
    LEFT JOIN (SELECT repo_slug, (earliest_signal_month || '-01')::date AS adoption_date
               FROM mart_ai_adoption WHERE earliest_signal_month IS NOT NULL) a
    USING (repo_slug)
""").df()
base_panel["month"] = pd.to_datetime(base_panel["month"])
base_panel["adoption_date"] = pd.to_datetime(base_panel["adoption_date"])

rows = []
for shift_months in (-2, -1, 0, 1, 2):
    panel = base_panel.copy()
    panel["adoption_date_shifted"] = panel["adoption_date"] + pd.DateOffset(months=shift_months)
    panel["treated_repo"] = panel["adoption_date_shifted"].notna().astype(int)
    panel["post"] = ((panel["adoption_date_shifted"].notna()) &
                      (panel["month"] >= panel["adoption_date_shifted"])).astype(int)
    panel["did"] = panel["treated_repo"] * panel["post"]
    panel["months_since"] = np.where(
        panel["post"] == 1,
        (panel["month"].dt.year - panel["adoption_date_shifted"].dt.year) * 12
        + (panel["month"].dt.month - panel["adoption_date_shifted"].dt.month),
        0,
    )
    panel["did_slope"] = panel["months_since"]
    indexed = panel.set_index(["repo_slug", "month_abs"])

    for col, label, unit in OUTCOMES:
        sub = indexed.dropna(subset=[col, "did", "did_slope"])
        mod = PanelOLS(sub[col], sub[["did", "did_slope"]], entity_effects=True, time_effects=True)
        res = mod.fit(cov_type="clustered", cluster_entity=True, cluster_time=True)
        rows.append(dict(
            shift_months=shift_months, label=label, col=col, unit=unit,
            beta_level=res.params["did"], se_level=res.std_errors["did"],
            p_level=res.pvalues["did"],
            beta_slope=res.params["did_slope"], se_slope=res.std_errors["did_slope"],
            p_slope=res.pvalues["did_slope"],
            n_entities=sub.index.get_level_values(0).nunique(), n_obs=len(sub),
        ))
        print(f"shift={shift_months:+d}mo {label:<22} level={res.params['did']:+.4f} "
              f"(p={res.pvalues['did']:.4f})  slope={res.params['did_slope']:+.4f} "
              f"(p={res.pvalues['did_slope']:.4f})")

out = pd.DataFrame(rows)
out.to_csv("analyses/timing_sensitivity_results.csv", index=False)

ALPHA_ADJ = 0.05 / 8
n_bonf = int(((out["p_level"] < ALPHA_ADJ) | (out["p_slope"] < ALPHA_ADJ)).sum())
print(f"\nBonferroni alpha={ALPHA_ADJ:.5f}; survivors across all shifts x outcomes x "
      f"level/slope ({len(out)*2} tests): {n_bonf}")
print("Saved: analyses/timing_sensitivity_results.csv")
