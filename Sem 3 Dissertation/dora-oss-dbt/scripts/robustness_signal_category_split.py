"""Review-bot vs. code-generation-assistant treatment-category split
(D-69, Phase 4). Reviewer #18B: "A review bot and a code-generation
assistant are different treatments and should at least be analyzed
separately." This dissertation's Methodological Limitations (D-67)
already disclosed that every causal design pools these into one binary
treatment; this attempts the stratified re-run that disclosure flagged
as not yet done.

Category definitions, copied (not re-imported -- detect_ai_signals.py
exits at import time if GITHUB_TOKEN is unset) from
scripts/detect_ai_signals.py's FILE_SIGNALS/PR_SIGNALS/COMMIT_SIGNALS
(21/12/11 signals, matching the dissertation's own stated breakdown
exactly -- cross-checked, not just trusted):
  - "review_bot" = PR_SIGNALS (a bot acting as a PR reviewer)
  - "code_gen"   = FILE_SIGNALS union COMMIT_SIGNALS (a configured
    generation tool, or a commit the tool co-authored -- both are
    evidence of generation, not just review)

For each repo with a datable earliest_signal_month, this determines
which category achieved that SAME earliest month (ties -- both
categories' earliest signal land in the same month -- are classified
"mixed" and excluded from both strata, the cleanest way to avoid
ambiguous attribution). Then re-runs the TWFE level+slope fit (identical
PanelOLS call as scripts/twfe_cs_slope_extension.py) with treated_repo
restricted to one category at a time, dropping the OTHER category's
repos entirely (not folding them into the never-treated control, which
would contaminate it) and keeping the full never-treated pool as control.

Output: analyses/signal_category_split_results.csv
"""
import duckdb
import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS

FILE_SIGNALS = {
    "coderabbit_config", "coderabbit_config_y", "copilot_workspace", "cursor_rules",
    "sweep_workflow", "claude_md", "devin_dir", "agents_md", "windsurfrules",
    "gemini_md", "gemini_settings", "aider_conf", "clinerules", "claude_settings",
    "codex_config", "cursor_rules_dir", "agent_md", "opencode_json", "goosehints",
    "roomodes", "copilot_instr_dir",
}
PR_SIGNALS = {
    "coderabbit_review", "copilot_review", "sweep_review", "sourcery_review",
    "codium_review", "coderabbit_body", "copilot_body", "devin_body",
    "gemini_review", "amazonq_review", "greptile_review", "ellipsis_review",
}
COMMIT_SIGNALS = {
    "copilot_coauth", "claude_coauth", "amazonq_coauth", "devin_coauth",
    "cursor_coauth", "copilot_coauth_vs", "claude_generated", "gemini_coauth",
    "aider_coauth", "openhands_coauth", "jules_coauth",
}
assert len(FILE_SIGNALS) == 21 and len(PR_SIGNALS) == 12 and len(COMMIT_SIGNALS) == 11

conn = duckdb.connect("data/warehouse.duckdb", read_only=True)

signals = conn.execute("""
    SELECT repo_slug, signal_key, adoption_month
    FROM raw.ai_signals
    WHERE match_count > 0 AND adoption_month IS NOT NULL
""").df()
signals["category"] = np.where(
    signals["signal_key"].isin(PR_SIGNALS), "review_bot",
    np.where(signals["signal_key"].isin(FILE_SIGNALS) | signals["signal_key"].isin(COMMIT_SIGNALS),
             "code_gen", "other"))
assert (signals["category"] != "other").all(), "unmapped signal_key found -- update category sets"

earliest_overall = signals.groupby("repo_slug")["adoption_month"].min().rename("earliest_month")
earliest_by_cat = signals.groupby(["repo_slug", "category"])["adoption_month"].min().reset_index()
merged = earliest_by_cat.merge(earliest_overall, on="repo_slug")
merged["is_earliest"] = merged["adoption_month"] == merged["earliest_month"]
at_earliest = merged[merged["is_earliest"]]
cat_counts = at_earliest.groupby("repo_slug")["category"].nunique()

review_bot_only = set(cat_counts[cat_counts == 1].index) & \
    set(at_earliest[at_earliest["category"] == "review_bot"]["repo_slug"])
code_gen_only = set(cat_counts[cat_counts == 1].index) & \
    set(at_earliest[at_earliest["category"] == "code_gen"]["repo_slug"])
mixed = set(earliest_overall.index) - review_bot_only - code_gen_only

print(f"Of {len(earliest_overall)} repos with a datable adoption month: "
      f"{len(review_bot_only)} review-bot-only, {len(code_gen_only)} code-gen "
      f"(file/commit), {len(mixed)} mixed (excluded from both strata)")

# -------------------------------------------------------------- TWFE ----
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
never_treated_repos = set(base_panel.loc[base_panel["adoption_date"].isna(), "repo_slug"].unique())

OUTCOMES = [
    ("df_monthly", "Deployment Frequency", "releases/month"),
    ("lt_p50_hours", "Lead Time", "hours"),
    ("cfr_monthly", "Change Failure Rate", "fraction"),
    ("mttr_p50_hours", "MTTR", "hours"),
]

rows = []
for arm_name, treated_set in (("review_bot_only", review_bot_only), ("code_gen_only", code_gen_only)):
    keep_repos = treated_set | never_treated_repos
    panel = base_panel[base_panel["repo_slug"].isin(keep_repos)].copy()
    panel["treated_repo"] = panel["adoption_date"].notna().astype(int)
    panel["post"] = ((panel["adoption_date"].notna()) & (panel["month"] >= panel["adoption_date"])).astype(int)
    panel["did"] = panel["treated_repo"] * panel["post"]
    panel["months_since"] = np.where(
        panel["post"] == 1,
        (panel["month"].dt.year - panel["adoption_date"].dt.year) * 12
        + (panel["month"].dt.month - panel["adoption_date"].dt.month),
        0,
    )
    panel["did_slope"] = panel["months_since"]
    indexed = panel.set_index(["repo_slug", "month_abs"])

    for col, label, unit in OUTCOMES:
        sub = indexed.dropna(subset=[col, "did", "did_slope"])
        mod = PanelOLS(sub[col], sub[["did", "did_slope"]], entity_effects=True, time_effects=True)
        res = mod.fit(cov_type="clustered", cluster_entity=True, cluster_time=True)
        rows.append(dict(
            arm=arm_name, label=label, col=col, unit=unit,
            beta_level=res.params["did"], se_level=res.std_errors["did"],
            p_level=res.pvalues["did"],
            beta_slope=res.params["did_slope"], se_slope=res.std_errors["did_slope"],
            p_slope=res.pvalues["did_slope"],
            n_treated=len(treated_set), n_entities=sub.index.get_level_values(0).nunique(),
            n_obs=len(sub),
        ))
        print(f"{arm_name:<16} {label:<22} level={res.params['did']:+.4f} (p={res.pvalues['did']:.4f})  "
              f"slope={res.params['did_slope']:+.4f} (p={res.pvalues['did_slope']:.4f})  "
              f"n_treated={len(treated_set)}")

out = pd.DataFrame(rows)
out.to_csv("analyses/signal_category_split_results.csv", index=False)
print("\nSaved: analyses/signal_category_split_results.csv")
