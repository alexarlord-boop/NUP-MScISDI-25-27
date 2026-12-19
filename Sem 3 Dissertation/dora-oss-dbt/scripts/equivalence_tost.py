#!/usr/bin/env python3
"""TOST (Two One-Sided Tests) equivalence testing for this dissertation's
null causal results (Backlog/D-67: "no equivalence test backs any null
claim -- non-significance should be read as 'not detected,' not 'shown
negligible'").

For each (design, level/slope, outcome), tests H0: |true effect| >= margin
against H1: |true effect| < margin, where margin is the design's own
already-disclosed (or, for slopes, freshly-derived using the identical
Duflo/Glennerster/Kremer 2007 formula already used everywhere else in this
dissertation) Minimum Detectable Effect in native units. This ties the
equivalence margin to a number this dissertation already treats as
principled -- "the smallest effect this design could reliably detect" --
rather than introducing a new, arbitrary negligibility threshold.

TOST mechanics (standard two one-sided z-tests):
  H01: Delta <= -margin   vs  Ha1: Delta > -margin   =>  z1 = (beta+margin)/se, p1 = 1-Phi(z1)
  H02: Delta >= +margin   vs  Ha2: Delta < +margin   =>  z2 = (beta-margin)/se, p2 = Phi(z2)
  p_tost = max(p1, p2); reject both nulls (conclude equivalence) if p_tost < alpha.
Uses the normal approximation throughout (consistent with how the MDE
formula itself is already derived everywhere in this dissertation), a
disclosed simplification -- not the t-distribution refinement D-65's
follow-up applied to one specific clustered-SE case.

Pure stdlib (csv + math), no pandas/scipy -- both hung on import in this
sandbox session for reasons unrelated to this script's logic; this script
only needs to read a handful of small, already-computed CSVs.

Inputs: analyses/its_clustered_se.csv, its_slope_significance.csv,
        twfe_did_results.csv, twfe_slope_results.csv,
        cs_did_results.csv, cs_slope_results.csv
Output: analyses/equivalence_tost.csv
"""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANALYSES = ROOT / "analyses"

Z_975 = 1.959963984540054
Z_80 = 0.8416212335729143
Z_MDE = Z_975 + Z_80  # same DGK convention as D-42/D-47/D-48/D-66
ALPHA = 0.05
ALPHA_ADJ = 0.05 / 8  # same 4-outcomes x 2-estimates family convention as D-56/D-65/D-66


def norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def tost(beta, se, margin):
    z1 = (beta + margin) / se
    p1 = 1 - norm_cdf(z1)
    z2 = (beta - margin) / se
    p2 = norm_cdf(z2)
    return max(p1, p2)


def read_csv(name):
    with open(ANALYSES / name, newline="") as f:
        return list(csv.DictReader(f))


def main():
    rows = []

    its_level = read_csv("its_clustered_se.csv")
    unit_by_col = {r["col"]: r["unit"] for r in its_level}
    for r in its_level:
        beta, se, margin = float(r["b2"]), float(r["se_cl"]), float(r["mde_cl_native"])
        p = tost(beta, se, margin)
        rows.append(dict(design="ITS", estimate="level", label=r["label"], col=r["col"],
                          unit=r["unit"], beta=beta, se=se, margin_native=margin,
                          p_tost=p, n=r["n_obs"]))

    its_slope = read_csv("its_slope_significance.csv")
    for r in its_slope:
        beta, se = float(r["b3"]), float(r["se_cl_b3"])
        margin = se * Z_MDE
        p = tost(beta, se, margin)
        rows.append(dict(design="ITS", estimate="slope", label=r["label"], col=r["col"],
                          unit=unit_by_col.get(r["col"], ""), beta=beta, se=se,
                          margin_native=margin, p_tost=p, n=r["n_obs"]))

    twfe_level = read_csv("twfe_did_results.csv")
    for r in twfe_level:
        beta, se, margin = float(r["did"]), float(r["se"]), float(r["mde_native"])
        p = tost(beta, se, margin)
        rows.append(dict(design="TWFE", estimate="level", label=r["label"], col=r["col"],
                          unit=r["unit"], beta=beta, se=se, margin_native=margin,
                          p_tost=p, n=r["n_obs"]))

    twfe_slope = read_csv("twfe_slope_results.csv")
    for r in twfe_slope:
        beta, se = float(r["beta_slope"]), float(r["se_slope"])
        margin = se * Z_MDE
        p = tost(beta, se, margin)
        rows.append(dict(design="TWFE", estimate="slope", label=r["label"], col=r["col"],
                          unit=r["unit"], beta=beta, se=se, margin_native=margin,
                          p_tost=p, n=r["n_obs"]))

    cs_level = read_csv("cs_did_results.csv")
    unit_by_col_cs = {r["col"]: r["unit"] for r in cs_level}
    for r in cs_level:
        beta, se, margin = float(r["att"]), float(r["se"]), float(r["mde_native"])
        p = tost(beta, se, margin)
        rows.append(dict(design="CS-DiD", estimate="level", label=r["label"], col=r["col"],
                          unit=r["unit"], beta=beta, se=se, margin_native=margin,
                          p_tost=p, n=r["n_obs"]))

    cs_slope = read_csv("cs_slope_results.csv")
    for r in cs_slope:
        beta, se = float(r["beta_slope"]), float(r["se_slope"])
        margin = se * Z_MDE
        p = tost(beta, se, margin)
        rows.append(dict(design="CS-DiD", estimate="slope", label=r["label"], col=r["col"],
                          unit=unit_by_col_cs.get(r["col"], ""), beta=beta, se=se,
                          margin_native=margin, p_tost=p, n=r.get("n_points", "")))

    for r in rows:
        for k in ("beta", "se", "margin_native", "p_tost"):
            r[k] = round(r[k], 6)
        r["equivalent_uncorrected"] = r["p_tost"] < ALPHA
        r["equivalent_bonferroni"] = r["p_tost"] < ALPHA_ADJ

    out_path = ANALYSES / "equivalence_tost.csv"
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"Bonferroni alpha (per design, 4 outcomes x 2 estimates): {ALPHA_ADJ:.5f}")
    designs = sorted(set(r["design"] for r in rows))
    for design in designs:
        sub = [r for r in rows if r["design"] == design]
        n_unc = sum(1 for r in sub if r["equivalent_uncorrected"])
        n_bonf = sum(1 for r in sub if r["equivalent_bonferroni"])
        print(f"{design}: {n_unc}/{len(sub)} equivalent (uncorrected), "
              f"{n_bonf}/{len(sub)} equivalent (Bonferroni)")
    for r in rows:
        print(r)
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
