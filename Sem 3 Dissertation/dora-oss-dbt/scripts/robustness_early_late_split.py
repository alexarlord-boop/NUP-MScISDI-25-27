"""Early-vs-late-adopter TWFE split (D-69 Phase 2 substitute for a full
Goodman-Bacon decomposition). Reviewer #18B asked for a Goodman-Bacon
decomposition of the D-47 TWFE estimate to explain why it diverges from
the Callaway-Sant'Anna (D-48) point estimates on CFR/MTTR. A full
decomposition (Goodman-Bacon 2021, weighting every pairwise 2x2 DiD
comparison by group-variance shares) was considered but not attempted:
a from-scratch implementation carries real correctness risk for a result
this consequential, and no trusted package (`bacondecomp`) could be
installed in this sandbox (no PyPI network access).

This substitute tests the SAME underlying concern -- does the TWFE
estimate depend on pooling early and late adopters, consistent with
Goodman-Bacon's "later-adopters implicitly controlling for earlier
adopters" bias mechanism -- without any new estimator math: it simply
splits the already-trusted D-47 TWFE fit (identical PanelOLS call, same
panel) into two independent fits, one using only early-half adopters
(by adoption-date median) against the full never-treated pool, one using
only late-half adopters against the same pool. If the two sub-samples'
point estimates diverge sharply from each other (and from the pooled
estimate), that is itself direct, interpretable evidence of
cohort-heterogeneity consistent with what Goodman-Bacon bias would
produce -- without claiming to quantify the bias's exact decomposition.

Output: analyses/early_late_split_results.csv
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

adoption_dates = panel.loc[panel["adoption_date"].notna(), ["repo_slug", "adoption_date"]].drop_duplicates()
median_date = adoption_dates["adoption_date"].median()
early_repos = set(adoption_dates.loc[adoption_dates["adoption_date"] <= median_date, "repo_slug"])
late_repos = set(adoption_dates.loc[adoption_dates["adoption_date"] > median_date, "repo_slug"])
never_treated_repos = set(panel.loc[panel["adoption_date"].isna(), "repo_slug"].unique())

print(f"Median adoption date: {median_date.date()}")
print(f"Early-half adopters: {len(early_repos)}, late-half: {len(late_repos)}, "
      f"never-treated: {len(never_treated_repos)}")

panel["treated_repo"] = panel["adoption_date"].notna().astype(int)
panel["post"] = ((panel["adoption_date"].notna()) & (panel["month"] >= panel["adoption_date"])).astype(int)
panel["did"] = panel["treated_repo"] * panel["post"]
indexed = panel.set_index(["repo_slug", "month_abs"])

rows = []
for split_name, treated_set in (("early_half", early_repos), ("late_half", late_repos)):
    keep_repos = treated_set | never_treated_repos
    sub_panel = indexed[indexed.index.get_level_values(0).isin(keep_repos)]
    for col, label, unit in OUTCOMES:
        sub = sub_panel.dropna(subset=[col, "did"])
        try:
            mod = PanelOLS(sub[col], sub[["did"]], entity_effects=True, time_effects=True)
            res = mod.fit(cov_type="clustered", cluster_entity=True, cluster_time=True)
            b, se, p = res.params["did"], res.std_errors["did"], res.pvalues["did"]
            n_entities = sub.index.get_level_values(0).nunique()
            rows.append(dict(split=split_name, label=label, col=col, unit=unit,
                              beta=b, se=se, p=p, n_entities=n_entities, n_obs=len(sub)))
            print(f"{split_name:<10} {label:<22} beta={b:+.4f} se={se:.4f} p={p:.4f} "
                  f"n_repos={n_entities} n_obs={len(sub)}")
        except Exception as e:
            print(f"{split_name} {label}: FAILED ({e})")

out = pd.DataFrame(rows)
out.to_csv("analyses/early_late_split_results.csv", index=False)
print("\nSaved: analyses/early_late_split_results.csv")

# Pooled reference (same as twfe_did_results.csv, recomputed here for a direct
# side-by-side with the two halves in the same table/run).
print("\n=== Pooled (full-sample) reference, for comparison ===")
pooled_rows = []
for col, label, unit in OUTCOMES:
    sub = indexed.dropna(subset=[col, "did"])
    mod = PanelOLS(sub[col], sub[["did"]], entity_effects=True, time_effects=True)
    res = mod.fit(cov_type="clustered", cluster_entity=True, cluster_time=True)
    b, se, p = res.params["did"], res.std_errors["did"], res.pvalues["did"]
    pooled_rows.append(dict(split="pooled", label=label, col=col, unit=unit, beta=b, se=se, p=p,
                             n_entities=sub.index.get_level_values(0).nunique(), n_obs=len(sub)))
    print(f"pooled     {label:<22} beta={b:+.4f} se={se:.4f} p={p:.4f}")
pd.concat([out, pd.DataFrame(pooled_rows)], ignore_index=True).to_csv(
    "analyses/early_late_split_results.csv", index=False)
print("\nUpdated analyses/early_late_split_results.csv with pooled row included")
