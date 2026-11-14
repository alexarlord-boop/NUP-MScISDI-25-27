"""Derive clustered-SE 95% CIs from analyses/its_clustered_se.csv.

Supervisor (2nd revision, 2026-11-14) caught that Table I's 95% CIs are still
HC3-based even though repository-clustered SEs are the stated primary
specification -- true for all four ITS outcomes, not just Lead Time. The
underlying beta2/se_cl values are already verified; this just adds the
deterministic bound (beta2 +/- 1.96*se_cl) as explicit columns so claims.yaml
can register them with real provenance instead of hand-typed table literals.
"""

import pandas as pd

SRC = "analyses/its_clustered_se.csv"

df = pd.read_csv(SRC)
df["ci_cl_lo"] = df["b2"] - 1.96 * df["se_cl"]
df["ci_cl_hi"] = df["b2"] + 1.96 * df["se_cl"]
df.to_csv(SRC, index=False)

for _, row in df.iterrows():
    print(f"{row['label']:22s} clustered 95% CI: [{row['ci_cl_lo']:+.3f}, {row['ci_cl_hi']:+.3f}]  "
          f"(was HC3 [{row['b2'] - 1.96*row['se_hc3']:+.3f}, {row['b2'] + 1.96*row['se_hc3']:+.3f}])")
