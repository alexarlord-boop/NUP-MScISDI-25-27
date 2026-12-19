#!/usr/bin/env python3
"""Bot-authored-PR sensitivity check (Backlog/D-67): the ingestion pipeline
never filters on PR author type. This recomputes Lead Time and Change
Failure Rate over the primary window (2023-01 to 2024-12, same as
mart_dora_proxies.sql) EXCLUDING PRs authored by any `[bot]`-suffixed
account, and re-runs the exact same cross-sectional AI-vs-non-AI
Mann-Whitney U comparison h5_mannwhitney.csv already reports, to see
whether the conclusion changes.

Deployment Frequency is NOT included: it is defined purely from GitHub
Releases (mart_dora_proxies.sql), never from PR counts, so bot-authored
PRs cannot affect it -- a dissertation.tex disclosure (D-67) incorrectly
implied otherwise and is corrected alongside this script.

MAJOR CAVEAT, discovered while writing this script (not previously known):
`raw.pull_requests.author` is NULL for ALL primary-window PRs in 255 of
339 repos (68.7% of primary-window merged PRs overall) -- author dates
with non-null values start later and extend to 2026, while null-author
rows stop at 2024-12-31, consistent with `author` being a field added to
ingest.py after most repos' original ingest and never backfilled for them.
This script therefore restricts BOTH variants (with/without bots) to the
85 of 339 repos where author is non-null for every primary-window PR, so
the two variants are at least comparable to each other -- but that
85-repo subsample is itself skewed (67 AI-signal vs. 18 non-AI, vs. the
full sample's roughly even split) and this sensitivity check's result
does not generalise to the full 181-vs-160 comparison. The coverage gap
itself, not just the bot-PR question it was meant to answer, is the
headline finding here and is disclosed as such.

Uses pure DuckDB SQL (replicating stg_pull_requests.sql's is_hotfix_label
regex and mart_dora_proxies.sql's window/aggregation exactly) plus a
stdlib-only Mann-Whitney U implementation (tie-corrected normal
approximation with continuity correction) -- no pandas/sklearn, both of
which were hanging on import in this sandbox session for reasons unrelated
to this script's logic.

Output: analyses/bot_pr_sensitivity.csv
"""
import csv
import math
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
WINDOW_START = "2023-01-01"
WINDOW_END = "2025-01-01"
ANCHOR_REPOS = ("angular/angular", "kubernetes/kubernetes",
                "microsoft/vscode", "tensorflow/tensorflow")


def mannwhitney_u(group1, group2):
    """Two-sided MWU p-value, tie-corrected normal approx with continuity
    correction -- matches scipy.stats.mannwhitneyu's asymptotic method."""
    n1, n2 = len(group1), len(group2)
    combined = sorted((v, 0) for v in group1) + sorted((v, 1) for v in group2)
    combined.sort(key=lambda t: t[0])
    ranks = [0.0] * len(combined)
    i = 0
    while i < len(combined):
        j = i
        while j < len(combined) and combined[j][0] == combined[i][0]:
            j += 1
        avg_rank = (i + 1 + j) / 2.0  # 1-indexed average rank over the tie block
        for k in range(i, j):
            ranks[k] = avg_rank
        i = j

    r1 = sum(r for r, (v, g) in zip(ranks, combined) if g == 0)
    u1 = r1 - n1 * (n1 + 1) / 2.0
    mean_u = n1 * n2 / 2.0

    # tie correction term
    tie_term = 0.0
    i = 0
    while i < len(combined):
        j = i
        while j < len(combined) and combined[j][0] == combined[i][0]:
            j += 1
        t = j - i
        if t > 1:
            tie_term += t ** 3 - t
        i = j
    N = n1 + n2
    var_u = (n1 * n2 / 12.0) * ((N + 1) - tie_term / (N * (N - 1)))
    if var_u <= 0:
        return float("nan"), float("nan")
    cc = 0.5 if u1 > mean_u else (-0.5 if u1 < mean_u else 0.0)
    z = (u1 - mean_u - cc) / math.sqrt(var_u)
    p = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))
    u_min = min(u1, n1 * n2 - u1)
    r_rb = 1 - (2 * u_min) / (n1 * n2) if u1 <= mean_u else -(1 - (2 * u_min) / (n1 * n2))
    return p, r_rb


def fetch_metrics(conn, exclude_bots, known_author_repos):
    author_filter = "and author not like '%[bot]%'" if exclude_bots else ""
    anchor_list = ",".join(f"'{r}'" for r in ANCHOR_REPOS)
    known_list = ",".join(f"'{r}'" for r in known_author_repos)
    sql = f"""
        with prs as (
            select
                repo_slug,
                date_diff('hour', created_at::timestamp, merged_at::timestamp) as cycle_hours,
                len(list_filter(labels, x -> lower(x) like '%bug%'
                                          or lower(x) like '%fix%'
                                          or lower(x) like '%regress%')) > 0 as is_hotfix
            from raw.pull_requests
            where merged_at is not null
              and date_diff('hour', created_at::timestamp, merged_at::timestamp) >= 0
              and merged_at::timestamp >= timestamp '{WINDOW_START}'
              and merged_at::timestamp <  timestamp '{WINDOW_END}'
              and repo_slug not in ({anchor_list})
              and repo_slug in ({known_list})
              {author_filter}
        )
        select
            repo_slug,
            count(*) as total_prs,
            median(cycle_hours) as lt_p50_hours,
            sum(is_hotfix::integer) as hotfix_prs,
            round(sum(is_hotfix::integer)::double / count(*), 4) as cfr_proxy
        from prs
        group by repo_slug
    """
    return {row[0]: dict(total_prs=row[1], lt_p50_hours=row[2],
                          hotfix_prs=row[3], cfr_proxy=row[4])
            for row in conn.execute(sql).fetchall()}


def main():
    conn = duckdb.connect(str(ROOT / "data" / "warehouse.duckdb"), read_only=True)

    has_ai = {row[0]: row[1] is not None for row in
              conn.execute("select repo_slug, ai_tier from raw.repo_metadata").fetchall()}

    # Coverage check: restrict to repos where `author` is non-null for every
    # primary-window merged PR (see module docstring -- most repos have it
    # null for ALL their PRs, an undisclosed ingestion-schema gap).
    coverage_rows = conn.execute(f"""
        select repo_slug, count(*) n, sum((author is null)::int) n_null
        from raw.pull_requests
        where merged_at is not null
          and merged_at::timestamp >= timestamp '{WINDOW_START}'
          and merged_at::timestamp <  timestamp '{WINDOW_END}'
        group by repo_slug
    """).fetchall()
    known_author_repos = {r[0] for r in coverage_rows if r[2] == 0}
    n_repos_total = len(coverage_rows)
    n_repos_known = len(known_author_repos)
    n_ai_known = sum(1 for r in known_author_repos if has_ai.get(r))
    print(f"Author-field coverage: {n_repos_known}/{n_repos_total} primary-window repos have "
          f"author recorded for every PR ({n_ai_known} AI-signal, "
          f"{n_repos_known - n_ai_known} non-AI) -- this check is restricted to that subsample.")

    with_bots = fetch_metrics(conn, exclude_bots=False, known_author_repos=known_author_repos)
    no_bots = fetch_metrics(conn, exclude_bots=True, known_author_repos=known_author_repos)

    n_total_prs = sum(v["total_prs"] for v in with_bots.values())
    n_bot_prs = sum(with_bots[r]["total_prs"] - no_bots.get(r, {"total_prs": 0})["total_prs"]
                     for r in with_bots)
    print(f"Within that subsample's primary-window merged PRs: {n_total_prs} total, "
          f"{n_bot_prs} bot-authored ({100*n_bot_prs/n_total_prs:.2f}%)")

    rows = []
    for variant_name, metrics in (("with_bots", with_bots), ("excl_bots", no_bots)):
        for outcome, key in (("Lead Time", "lt_p50_hours"), ("Change Failure Rate", "cfr_proxy")):
            ai_vals = [metrics[r][key] for r in known_author_repos
                       if r in metrics and has_ai.get(r) and metrics[r][key] is not None]
            non_vals = [metrics[r][key] for r in known_author_repos
                        if r in metrics and not has_ai.get(r) and metrics[r][key] is not None]
            p, r_rb = mannwhitney_u(ai_vals, non_vals)
            rows.append(dict(variant=variant_name, outcome=outcome,
                              ai_median=round(sorted(ai_vals)[len(ai_vals)//2], 4),
                              non_ai_median=round(sorted(non_vals)[len(non_vals)//2], 4),
                              n_ai=len(ai_vals), n_non_ai=len(non_vals),
                              p=round(p, 4), r_rb=round(r_rb, 4)))

    out_path = ROOT / "analyses" / "bot_pr_sensitivity.csv"
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    cov_path = ROOT / "analyses" / "bot_pr_author_coverage.csv"
    with open(cov_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["n_repos_total", "n_repos_known_author", "n_ai_known", "n_non_ai_known",
                    "n_total_prs_known", "n_bot_prs_known", "bot_pct_known"])
        w.writerow([n_repos_total, n_repos_known, n_ai_known, n_repos_known - n_ai_known,
                    n_total_prs, n_bot_prs, round(100 * n_bot_prs / n_total_prs, 2)])

    for r in rows:
        print(r)
    print(f"\nWrote {out_path}\nWrote {cov_path}")
    conn.close()


if __name__ == "__main__":
    main()
