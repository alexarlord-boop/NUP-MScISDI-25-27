#!/usr/bin/env python3
"""
MVP sanity check: print DORA rankings and validate against Sánchez Ruiz et al. (2023).

Run from project root after `dbt build`:
    python analyses/sanity_check.py

Anchor expectations from Sánchez Ruiz et al. (2023):
  - microsoft/vscode     → highest Deployment Frequency of the 4 anchors
  - angular/angular      → structured, regular releases
  - kubernetes/kubernetes → high PR volume, moderate lead time
  - tensorflow/tensorflow → slowest release cadence of the 4 anchors
Expected relative ranking: vscode ≈ angular > kubernetes > tensorflow
"""
import sys
import duckdb
import pandas as pd
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "warehouse.duckdb"

if not DB_PATH.exists():
    sys.exit(f"Database not found at {DB_PATH}\nRun: python scripts/ingest.py && dbt build")

conn = duckdb.connect(str(DB_PATH), read_only=True)

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 120)
pd.set_option("display.float_format", "{:.2f}".format)

print("\n=== Full Ranking (mart_performance_index) ===\n")
full = conn.execute("""
    select
        repo_slug,
        performance_tier                        as tier,
        composite_score                         as score,
        deployment_frequency                    as df_rel_mo,
        lead_time_p50_hours                     as lt_p50_h,
        round(change_failure_rate_proxy * 100, 1) as cfr_pct,
        mttr_p50_hours                          as mttr_p50_h,
        total_prs,
        total_releases
    from mart_performance_index
    order by composite_score desc
""").fetchdf()
print(full.to_string(index=False))

print("\n=== Tier Distribution ===\n")
dist = conn.execute("""
    select performance_tier as tier, count(*) as n,
           round(avg(composite_score), 3) as avg_score
    from mart_performance_index
    group by performance_tier
    order by avg_score desc
""").fetchdf()
print(dist.to_string(index=False))

print("\n=== Sánchez Ruiz et al. (2023) Anchor Validation ===\n")
anchors = conn.execute("""
    select
        repo_slug,
        performance_tier                        as tier,
        composite_score                         as score,
        deployment_frequency                    as df_rel_mo,
        lead_time_p50_hours                     as lt_p50_h,
        total_prs,
        total_releases
    from mart_performance_index
    where repo_slug in (
        'microsoft/vscode',
        'angular/angular',
        'kubernetes/kubernetes',
        'tensorflow/tensorflow'
    )
    order by composite_score desc
""").fetchdf()
print(anchors.to_string(index=False))
print("\nExpected order: vscode ≈ angular > kubernetes > tensorflow")

# Automated check
if len(anchors) == 4:
    order = anchors["repo_slug"].tolist()
    tf_idx = next((i for i, r in enumerate(order) if "tensorflow" in r), None)
    vs_idx = next((i for i, r in enumerate(order) if "vscode" in r), None)
    if tf_idx is not None and vs_idx is not None and vs_idx < tf_idx:
        print("Anchor order check: PASS (vscode ranks above tensorflow)")
    else:
        print("Anchor order check: FAIL — investigate proxy computation")
else:
    print(f"Warning: only {len(anchors)}/4 anchor repos found in output")

conn.close()
