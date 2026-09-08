#!/usr/bin/env python3
"""Rosenbaum sensitivity bounds for the PSM matched comparison.

1. Replicates the notebook's PSM spec exactly (cell 72 of dora_explorer.ipynb:
   logit propensity via LogisticRegression(random_state=42) on standardized
   features, caliper = 0.2 * SD(logit propensity), greedy 1:1 NN without
   replacement in treated-index order). Reproducing the published pair count
   doubles as a reproducibility check of the notebook.
2. Computes Wilcoxon signed-rank tests at Gamma=1 (sanity check vs published
   p-values) and Rosenbaum bounds over a Gamma grid: the upper/lower bound
   one-sided p-values for the signed-rank statistic under hidden bias of
   magnitude Gamma (Rosenbaum 2002, ch. 4; the psens/rbounds formulation).

All four DORA rank columns (df_rank, lt_rank, cfr_rank, composite_score) are
oriented "higher = better performance" (verified against the raw metrics they
rank). For a NULL result the informative quantity is gamma_star_better: the
smallest Gamma at which hidden bias could make "AI performs better" turn
significant. Small values (near 1) = fragile null, i.e. even mild unmeasured
confounding could flip this outcome to "significant"; larger = sturdier null.
gamma_star_worse is the analogous bound for "AI performs worse" turning
significant, and is the more policy-relevant number when the raw/unmatched
comparison already pointed toward AI being worse (as it does for CFR).

D-32 (2026-09-08): for an outcome that is ALREADY significant at Gamma=1 (Deploy
Freq and CFR, since the D-30/D-31 recompute), gamma_star_better/worse in the
SAME direction as the observed effect are trivially 1.0 -- not informative. The
informative quantity there is gamma_lose: the smallest Gamma at which the
conservative (pessimistic) bound p_upper rises above 0.05 in the OBSERVED
direction, i.e. how much hidden bias would be needed to make the finding stop
being significant. Computed only for outcomes significant at Gamma=1; blank
otherwise (gamma_star_better/worse already cover the null case).

Output: analyses/psm_sensitivity.csv
"""
import numpy as np
import pandas as pd
import duckdb
from pathlib import Path
from scipy import stats as sp_stats
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors

ROOT = Path(__file__).resolve().parent.parent

FEATS = ["eco_Java", "eco_JavaScript", "eco_Python", "eco_Rust", "eco_TypeScript",
         "repo_age_months", "log_contributors", "log_stars", "log_forks",
         "release_regularity", "pr_velocity", "lang_purity"]

OUTCOMES = [("composite_score", "Composite"), ("df_rank", "Deploy Freq"),
            ("lt_rank", "Lead Time"), ("cfr_rank", "CFR")]


def replicate_matching():
    conn = duckdb.connect(str(ROOT / "data" / "warehouse.duckdb"), read_only=True)
    # ORDER BY repo_slug (D-20/item 9): the greedy 1:1 matching below is
    # order-sensitive (whichever treated repo is processed first claims the
    # best-available control); without an explicit sort, DuckDB's scan order
    # for this join isn't guaranteed stable across rebuilds. Must match the
    # notebook's own PSM cell (s23-code) exactly, since this script exists to
    # independently verify that cell's output.
    df = conn.execute("""
        SELECT m.repo_slug, m.has_ai_signal::int as treated,
               m.df_rank, m.lt_rank, m.cfr_rank, m.composite_score,
               m.ecosystem,
               p.repo_age_months, p.log_contributors, p.log_stars, p.log_forks,
               p.release_regularity, p.pr_velocity, p.lang_purity
        FROM mart_ai_adoption m
        JOIN mart_predictor_features p USING (repo_slug)
        ORDER BY m.repo_slug
    """).df()
    for e in ["Java", "JavaScript", "Python", "Rust", "TypeScript"]:
        df[f"eco_{e}"] = (df["ecosystem"] == e).astype(float)
    for col in FEATS:
        df[col] = df[col].fillna(df[col].median())

    Xs = StandardScaler().fit_transform(df[FEATS].values)
    lr = LogisticRegression(max_iter=5000, random_state=42).fit(Xs, df["treated"].values)
    df["pscore"] = lr.predict_proba(Xs)[:, 1]
    df["logit_ps"] = np.log(df["pscore"] / (1 - df["pscore"].clip(1e-6, 1 - 1e-6)))
    caliper = 0.2 * df["logit_ps"].std()

    treated_idx = df.index[df["treated"] == 1].tolist()
    control_idx = df.index[df["treated"] == 0].tolist()
    nn = NearestNeighbors(n_neighbors=1, metric="euclidean")
    nn.fit(df.loc[control_idx, "logit_ps"].values.reshape(-1, 1))
    dists, nni = nn.kneighbors(df.loc[treated_idx, "logit_ps"].values.reshape(-1, 1))

    pairs, used = [], set()
    for i, (dist, ci) in enumerate(zip(dists.flatten(), nni.flatten())):
        cidx = control_idx[ci]
        if dist <= caliper and cidx not in used:
            pairs.append((treated_idx[i], cidx))
            used.add(cidx)
    return df, pairs, caliper


def rosenbaum_bounds(diffs, gamma):
    """Upper and lower bound one-sided p-values for Wilcoxon signed-rank
    under hidden bias Gamma (normal approximation; ties in |d| mid-ranked,
    zero differences dropped — matches the rbounds::psens convention)."""
    d = diffs[diffs != 0]
    if len(d) == 0:
        return np.nan, np.nan
    ranks = sp_stats.rankdata(np.abs(d))
    T = ranks[d > 0].sum()          # signed-rank statistic for positive diffs
    s1, s2 = ranks.sum(), (ranks ** 2).sum()
    out = []
    for lam in (gamma / (1 + gamma), 1 / (1 + gamma)):   # upper-, lower-bound
        mu, var = lam * s1, lam * (1 - lam) * s2
        z = (T - mu) / np.sqrt(var)
        out.append(1 - sp_stats.norm.cdf(z))
    return out[0], out[1]   # (p_upper, p_lower) for H1: diffs > 0


def main():
    df, pairs, caliper = replicate_matching()
    t_m = df.loc[[p[0] for p in pairs]].reset_index(drop=True)
    c_m = df.loc[[p[1] for p in pairs]].reset_index(drop=True)
    n_treated = int(df["treated"].sum())
    print(f"Replication: caliper={caliper:.3f} (logit units, = 0.2 SD of logit PS); "
          f"matched pairs: {len(pairs)}/{n_treated}")

    gammas = np.round(np.arange(1.0, 3.01, 0.01), 2)
    rows = []
    for col, label in OUTCOMES:
        diffs = (t_m[col] - c_m[col]).dropna().values
        # Gamma=1 sanity check: two-sided Wilcoxon signed-rank
        nz = diffs[diffs != 0]
        w = sp_stats.wilcoxon(nz) if len(nz) else None
        # All four rank columns are oriented "higher = better performance"
        # (verified: df_rank corr(+) with deployment_frequency; lt_rank,
        # cfr_rank, mttr_rank corr(-) with their raw hours/rate — i.e. faster/
        # lower-failure repos get a HIGHER rank). So diffs = AI - control > 0
        # means AI performs BETTER on this dimension; diffs < 0 means worse.
        # For each direction, find smallest Gamma where the LOWER bound p
        # (the bound favourable to finding an effect) crosses 0.05.
        g_better = g_worse = None
        for g in gammas:
            _, p_low_better = rosenbaum_bounds(diffs, g)     # H1: AI > control (AI better)
            _, p_low_worse = rosenbaum_bounds(-diffs, g)     # H1: AI < control (AI worse)
            if g_better is None and p_low_better < 0.05:
                g_better = g
            if g_worse is None and p_low_worse < 0.05:
                g_worse = g
            if g_better and g_worse:
                break

        # D-32: if already significant at Gamma=1 in one direction, gamma_lose
        # is the informative bound (see module docstring) -- find it by walking
        # the SAME direction's conservative (upper) bound up until it exceeds 0.05.
        g_lose = None
        sig_at_1 = w is not None and w.pvalue < 0.05
        if sig_at_1:
            observed_diffs = diffs if np.median(nz) > 0 else -diffs
            for g in gammas:
                p_upper, _ = rosenbaum_bounds(observed_diffs, g)
                if p_upper > 0.05:
                    g_lose = g
                    break

        rows.append({
            "outcome": label, "n_pairs": len(diffs),
            "wilcoxon_p_gamma1": round(float(w.pvalue), 4) if w else np.nan,
            "gamma_star_better": g_better,  # bias needed to make "AI better" significant
            "gamma_star_worse": g_worse,    # bias needed to make "AI worse" significant
            "gamma_lose": g_lose,           # bias needed to LOSE significance (only if sig at Gamma=1)
        })
        print(f"{label:<12} n={len(diffs):>3}  p(Γ=1, two-sided)={rows[-1]['wilcoxon_p_gamma1']}"
              f"  Γ*(better)={g_better}  Γ*(worse)={g_worse}  Γ(lose)={g_lose}")

    out = ROOT / "analyses" / "psm_sensitivity.csv"
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"written: {out}")


if __name__ == "__main__":
    main()
