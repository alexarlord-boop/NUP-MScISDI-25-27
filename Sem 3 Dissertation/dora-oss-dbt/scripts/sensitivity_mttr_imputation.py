#!/usr/bin/env python3
"""
Supervisor-requested sensitivity check (dissertation PDF p31): "Please test
how this neutral-value decision affects the composite score and quartile
placement. Missing PR, release or issue data should not unintentionally
advantage a repository."

Section 3.6 already discloses the neutral-0.5-imputation design qualitatively,
with one worked example (facebook/flow, #11, Elite-tier on two imputed
dimensions). This quantifies it across all affected repositories, not just
that one case: compares the current design (missing dimension -> coalesce to
0.5) against an alternative (missing dimension -> drop from the mean, i.e.
each repo's composite is the mean of whichever dimensions it actually has)
and reports exactly how many repositories' quartile tier changes, and in
which direction. Read-only against the warehouse.
"""
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy import stats as sp_stats

OUT_DIR = Path("analyses")
conn = duckdb.connect("data/warehouse.duckdb", read_only=True)

# ── Current design: coalesce missing dims to 0.5 (mirrors mart_performance_index.sql) ──
current = conn.execute("""
    with df_ranked as (
        select repo_slug, deployment_frequency, lead_time_p50_hours,
               change_failure_rate_proxy, mttr_p50_hours,
               percent_rank() over (order by deployment_frequency) as df_rank
        from mart_dora_proxies
    ),
    lt_ranked as (
        select repo_slug, percent_rank() over (order by lead_time_p50_hours desc) as lt_rank_raw
        from mart_dora_proxies where lead_time_p50_hours is not null
    ),
    cfr_ranked as (
        select repo_slug, percent_rank() over (order by change_failure_rate_proxy desc) as cfr_rank_raw
        from mart_dora_proxies where change_failure_rate_proxy is not null
    ),
    mttr_ranked as (
        select repo_slug, percent_rank() over (order by mttr_p50_hours desc) as mttr_rank_raw
        from mart_dora_proxies where mttr_p50_hours is not null
    )
    select d.repo_slug, d.df_rank,
           lt.lt_rank_raw, c.cfr_rank_raw, m.mttr_rank_raw,
           coalesce(lt.lt_rank_raw, 0.5)  as lt_rank,
           coalesce(c.cfr_rank_raw, 0.5)  as cfr_rank,
           coalesce(m.mttr_rank_raw, 0.5) as mttr_rank
    from df_ranked d
    left join lt_ranked lt using (repo_slug)
    left join cfr_ranked c using (repo_slug)
    left join mttr_ranked m using (repo_slug)
""").df()

current["composite_current"] = current[["df_rank", "lt_rank", "cfr_rank", "mttr_rank"]].mean(axis=1)
current["n_missing"] = current[["lt_rank_raw", "cfr_rank_raw", "mttr_rank_raw"]].isna().sum(axis=1)

# Use the ACTUAL committed performance_tier for the current design rather than
# recomputing it via qcut: mart_performance_index.sql breaks composite_score ties
# with `order by composite_score, repo_slug` (the deterministic D-21 tiebreaker),
# and this script's own population is especially tie-prone (many repos share an
# imputed 0.5 on one or more dimensions) -- recomputing tier assignment here without
# that same tie-break risks disagreeing with the real pipeline at quartile boundaries.
committed_tier = conn.execute(
    "select repo_slug, performance_tier from mart_performance_index"
).df()
current = current.merge(committed_tier, on="repo_slug", how="left")
current = current.rename(columns={"performance_tier": "tier_current"})

# ── Alternative design: drop missing dims from the mean (dynamic average) ──────
dim_cols_raw = {"df_rank": current["df_rank"], "lt_rank": current["lt_rank_raw"],
                "cfr_rank": current["cfr_rank_raw"], "mttr_rank": current["mttr_rank_raw"]}
dims_df = pd.DataFrame(dim_cols_raw)
current["composite_alt"] = dims_df.mean(axis=1, skipna=True)  # df_rank never null


def assign_tier_ntile4(df, score_col):
    """Replicates SQL's `ntile(4) over (order by {score_col}, repo_slug)` exactly,
    including its handling of N not divisible by 4 (the first `N % 4` groups get
    one extra row) -- matching mart_performance_index.sql's own deterministic
    repo_slug tiebreak, rather than pandas' qcut (which breaks ties by row order)."""
    order = df.sort_values([score_col, "repo_slug"], kind="stable").index
    n = len(order)
    base, remainder = divmod(n, 4)
    sizes = [base + 1 if g < remainder else base for g in range(4)]
    labels = []
    for g, size in enumerate(sizes):
        labels.extend([["Low", "Medium", "High", "Elite"][g]] * size)
    return pd.Series(labels, index=order).reindex(df.index)


current["tier_alt"] = assign_tier_ntile4(current, "composite_alt")

TIER_ORDER = {"Low": 0, "Medium": 1, "High": 2, "Elite": 3}
current["tier_current_n"] = current["tier_current"].map(TIER_ORDER).astype(int)
current["tier_alt_n"] = current["tier_alt"].map(TIER_ORDER).astype(int)
current["tier_delta"] = current["tier_current_n"] - current["tier_alt_n"]

n_missing_any = int((current["n_missing"] > 0).sum())
affected = current[current["n_missing"] > 0]
print(f"Repositories with >=1 missing dimension: {n_missing_any}/341")
print(f"  (expect ~104 MTTR-only + 6 LT/CFR, some overlap)")

n_changed = int((affected["tier_delta"] != 0).sum())
n_advantaged = int((affected["tier_delta"] > 0).sum())  # current tier HIGHER than alt
n_disadvantaged = int((affected["tier_delta"] < 0).sum())
print(f"\nOf the {n_missing_any} affected repositories:")
print(f"  tier UNCHANGED between current (0.5-impute) and alternative (observed-only mean): "
      f"{n_missing_any - n_changed}")
print(f"  tier HIGHER under current than alternative (advantaged by neutral imputation): {n_advantaged}")
print(f"  tier LOWER under current than alternative (disadvantaged): {n_disadvantaged}")

rho, p_rho = sp_stats.spearmanr(current["composite_current"], current["composite_alt"])
print(f"\nSpearman rho between composite_current and composite_alt, full N=341: {rho:.4f} (p={p_rho:.2e})")

ff = current[current["repo_slug"] == "facebook/flow"]
if len(ff):
    row = ff.iloc[0]
    print(f"\nfacebook/flow: tier_current={row['tier_current']}  tier_alt={row['tier_alt']}  "
          f"composite_current={row['composite_current']:.4f}  composite_alt={row['composite_alt']:.4f}")

current.to_csv(OUT_DIR / "sensitivity_mttr_imputation_full.csv", index=False)

summary = pd.DataFrame([{
    "n_affected": n_missing_any,
    "n_tier_unchanged": n_missing_any - n_changed,
    "n_tier_advantaged": n_advantaged,
    "n_tier_disadvantaged": n_disadvantaged,
    "spearman_rho": round(rho, 4),
}])
summary.to_csv(OUT_DIR / "sensitivity_mttr_imputation_summary.csv", index=False)
print("\n=== Summary ===")
print(summary.to_string(index=False))
print("\nDone.")
