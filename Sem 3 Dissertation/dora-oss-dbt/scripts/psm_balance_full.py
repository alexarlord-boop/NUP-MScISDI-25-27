#!/usr/bin/env python3
"""Full covariate balance table for the PSM match (Track B / CauSE'27 review
audit, 2026-12-19): the published balance table (Table tab:psm_balance) only
reports |SMD| for 5 of the 8 covariates named in prose as the matching
specification (ecosystem, log-Stars, log-Contributors, repository age,
log-Forks, release regularity, PR velocity, language purity) -- the
notebook's BAL_FEATS list (cell 72) silently omits ecosystem dummies,
log-Forks, and language purity. Reviewer #18B flagged the identical pattern
in the CauSE'27 paper ("PSM balance is reported for 'three of five'
covariates, but the matching uses eight").

This script reuses scripts/psm_sensitivity.py's replicate_matching() (the
already-independently-verified exact reproduction of notebook cell 72's
matching) and computes |SMD| for every one of the 12 model columns (the 5
one-hot ecosystem dummies reported individually, since a single pooled
"ecosystem" SMD is not a standard balance statistic for a categorical
variable represented as dummies).

Output: analyses/psm_balance_full.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from psm_sensitivity import replicate_matching, FEATS  # noqa: E402

LABELS = {
    "eco_Java": "Ecosystem: Java",
    "eco_JavaScript": "Ecosystem: JavaScript",
    "eco_Python": "Ecosystem: Python",
    "eco_Rust": "Ecosystem: Rust",
    "eco_TypeScript": "Ecosystem: TypeScript",
    "repo_age_months": "Repo age (months)",
    "log_contributors": "log(Contributors)",
    "log_stars": "log(Stars)",
    "log_forks": "log(Forks)",
    "release_regularity": "Release regularity",
    "pr_velocity": "PR velocity",
    "lang_purity": "Language purity",
}


def smd(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    pooled_sd = np.sqrt((a.std() ** 2 + b.std() ** 2) / 2 + 1e-9)
    return (a.mean() - b.mean()) / pooled_sd


def main():
    df, pairs, caliper = replicate_matching()
    t_m = df.loc[[p[0] for p in pairs]]
    c_m = df.loc[[p[1] for p in pairs]]
    t_raw = df[df["treated"] == 1]
    c_raw = df[df["treated"] == 0]

    rows = []
    for f in FEATS:
        raw = abs(smd(t_raw[f], c_raw[f]))
        matched = abs(smd(t_m[f], c_m[f]))
        rows.append(dict(covariate=f, label=LABELS[f], smd_raw=round(float(raw), 4),
                          smd_matched=round(float(matched), 4),
                          balanced_matched=bool(matched < 0.1)))

    out = pd.DataFrame(rows)
    n_unbalanced = int((~out["balanced_matched"]).sum())
    print(f"Matched pairs: {len(pairs)}/{int(df['treated'].sum())} (caliper={caliper:.3f})")
    print(f"Covariates checked: {len(out)} of {len(FEATS)} model features")
    print(f"Unbalanced after matching (|SMD|>=0.1): {n_unbalanced}/{len(out)}")
    print(out.to_string(index=False))

    out_path = ROOT / "analyses" / "psm_balance_full.csv"
    out.to_csv(out_path, index=False)
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
