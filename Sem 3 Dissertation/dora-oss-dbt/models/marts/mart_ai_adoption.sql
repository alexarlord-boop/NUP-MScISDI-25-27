-- RQ4: AI-signal adoption joined with DORA performance (v4 — 33 signals).
--
-- ai_tier:
--   1 = high-confidence (bot reviewers, config files, commit trailers)
--   2 = broad (PR body boilerplate only)
--   null = no signal detected
--
-- ai_intensity = log1p(total match count across all 33 signals)

with perf as (
    select *
    from {{ ref('mart_performance_index') }}
),

signals as (
    select
        repo_slug,
        ecosystem,
        ai_tier,
        ai_adoption_month,
        case
            when ai_adoption_month is not null
             and ai_adoption_month != 'nan'
             and created_at_repo is not null
                then date_diff(
                    'month',
                    created_at_repo::date,
                    (ai_adoption_month || '-01')::date
                )
            else null
        end as months_to_ai_adoption
    from raw.repo_metadata
),

-- Per-signal counts aggregated to repo level
signal_agg as (
    select
        repo_slug,

        -- ── Claude / Anthropic ────────────────────────────────────────────────
        max(case when signal_key = 'claude_md'        then match_count else 0 end) as claude_md_count,
        max(case when signal_key = 'claude_settings'  then match_count else 0 end) as claude_settings_count,
        max(case when signal_key = 'claude_coauth'    then match_count else 0 end) as claude_coauth_count,
        max(case when signal_key = 'claude_generated' then match_count else 0 end) as claude_generated_count,

        -- ── GitHub Copilot ────────────────────────────────────────────────────
        max(case when signal_key = 'copilot_workspace'  then match_count else 0 end) as copilot_workspace_count,
        max(case when signal_key = 'copilot_review'     then match_count else 0 end) as copilot_review_count,
        max(case when signal_key = 'copilot_body'       then match_count else 0 end) as copilot_body_count,
        max(case when signal_key = 'copilot_coauth'     then match_count else 0 end) as copilot_coauth_count,
        max(case when signal_key = 'copilot_coauth_vs'  then match_count else 0 end) as copilot_coauth_vs_count,

        -- ── CodeRabbit ────────────────────────────────────────────────────────
        max(case when signal_key = 'coderabbit_config'   then match_count else 0 end) as coderabbit_config_count,
        max(case when signal_key = 'coderabbit_config_y' then match_count else 0 end) as coderabbit_config_y_count,
        max(case when signal_key = 'coderabbit_review'   then match_count else 0 end) as coderabbit_review_count,
        max(case when signal_key = 'coderabbit_body'     then match_count else 0 end) as coderabbit_body_count,

        -- ── Cursor ────────────────────────────────────────────────────────────
        max(case when signal_key = 'cursor_rules'  then match_count else 0 end) as cursor_rules_count,
        max(case when signal_key = 'cursor_coauth' then match_count else 0 end) as cursor_coauth_count,

        -- ── Gemini ────────────────────────────────────────────────────────────
        max(case when signal_key = 'gemini_md'     then match_count else 0 end) as gemini_md_count,
        max(case when signal_key = 'gemini_settings' then match_count else 0 end) as gemini_settings_count,
        max(case when signal_key = 'gemini_review' then match_count else 0 end) as gemini_review_count,
        max(case when signal_key = 'gemini_coauth' then match_count else 0 end) as gemini_coauth_count,

        -- ── Amazon Q / Devin / other ─────────────────────────────────────────
        max(case when signal_key = 'amazonq_review' then match_count else 0 end) as amazonq_review_count,
        max(case when signal_key = 'amazonq_coauth' then match_count else 0 end) as amazonq_coauth_count,
        max(case when signal_key = 'devin_dir'      then match_count else 0 end) as devin_dir_count,
        max(case when signal_key = 'devin_body'     then match_count else 0 end) as devin_body_count,
        max(case when signal_key = 'devin_coauth'   then match_count else 0 end) as devin_coauth_count,

        -- ── Other file signals ────────────────────────────────────────────────
        max(case when signal_key = 'agents_md'       then match_count else 0 end) as agents_md_count,
        max(case when signal_key = 'sweep_workflow'   then match_count else 0 end) as sweep_workflow_count,
        max(case when signal_key = 'sweep_review'     then match_count else 0 end) as sweep_review_count,
        max(case when signal_key = 'sourcery_review'  then match_count else 0 end) as sourcery_review_count,
        max(case when signal_key = 'codium_review'    then match_count else 0 end) as codium_review_count,
        max(case when signal_key = 'windsurfrules'    then match_count else 0 end) as windsurfrules_count,
        max(case when signal_key = 'aider_conf'       then match_count else 0 end) as aider_conf_count,
        max(case when signal_key = 'clinerules'       then match_count else 0 end) as clinerules_count,
        max(case when signal_key = 'codex_config'     then match_count else 0 end) as codex_config_count,

        -- ── Tool-level aggregates ─────────────────────────────────────────────
        (
            max(case when signal_key = 'claude_md'        then match_count else 0 end) +
            max(case when signal_key = 'claude_settings'  then match_count else 0 end) +
            max(case when signal_key = 'claude_coauth'    then match_count else 0 end) +
            max(case when signal_key = 'claude_generated' then match_count else 0 end)
        ) as claude_total_matches,

        (
            max(case when signal_key = 'copilot_workspace'  then match_count else 0 end) +
            max(case when signal_key = 'copilot_review'     then match_count else 0 end) +
            max(case when signal_key = 'copilot_body'       then match_count else 0 end) +
            max(case when signal_key = 'copilot_coauth'     then match_count else 0 end) +
            max(case when signal_key = 'copilot_coauth_vs'  then match_count else 0 end)
        ) as copilot_total_matches,

        (
            max(case when signal_key = 'coderabbit_config'   then match_count else 0 end) +
            max(case when signal_key = 'coderabbit_config_y' then match_count else 0 end) +
            max(case when signal_key = 'coderabbit_review'   then match_count else 0 end) +
            max(case when signal_key = 'coderabbit_body'     then match_count else 0 end)
        ) as coderabbit_total_matches,

        (
            max(case when signal_key = 'cursor_rules'  then match_count else 0 end) +
            max(case when signal_key = 'cursor_coauth' then match_count else 0 end)
        ) as cursor_total_matches,

        (
            max(case when signal_key = 'gemini_md'       then match_count else 0 end) +
            max(case when signal_key = 'gemini_settings' then match_count else 0 end) +
            max(case when signal_key = 'gemini_review'   then match_count else 0 end) +
            max(case when signal_key = 'gemini_coauth'   then match_count else 0 end)
        ) as gemini_total_matches,

        -- ── Overall intensity ─────────────────────────────────────────────────
        sum(match_count)                   as total_match_count,
        ln(1 + sum(match_count))           as ai_intensity,

        -- ── Earliest adoption date across all signals ─────────────────────────
        min(case when match_count > 0 then adoption_month end) as earliest_signal_month

    from raw.ai_signals
    group by 1
)

select
    p.repo_slug,
    s.ecosystem,
    p.performance_tier,
    p.composite_score,
    p.df_rank,
    p.lt_rank,
    p.cfr_rank,
    p.mttr_rank,

    -- AI signal summary
    s.ai_tier,
    s.ai_adoption_month,
    s.months_to_ai_adoption,
    (s.ai_tier is not null)  as has_ai_signal,
    (s.ai_tier = 1)          as is_tier1_ai,

    -- Continuous intensity (log1p of total matches across all 33 signals)
    coalesce(sa.ai_intensity,     0) as ai_intensity,
    coalesce(sa.total_match_count, 0) as total_match_count,
    sa.earliest_signal_month,

    -- Tool-level totals
    coalesce(sa.claude_total_matches,    0) as claude_total_matches,
    coalesce(sa.copilot_total_matches,   0) as copilot_total_matches,
    coalesce(sa.coderabbit_total_matches,0) as coderabbit_total_matches,
    coalesce(sa.cursor_total_matches,    0) as cursor_total_matches,
    coalesce(sa.gemini_total_matches,    0) as gemini_total_matches,

    -- Per-signal counts (key signals)
    coalesce(sa.claude_coauth_count,    0) as claude_coauth_count,
    coalesce(sa.claude_generated_count, 0) as claude_generated_count,
    coalesce(sa.claude_md_count,        0) as claude_md_count,
    coalesce(sa.agents_md_count,        0) as agents_md_count,
    coalesce(sa.copilot_coauth_vs_count,0) as copilot_coauth_vs_count,
    coalesce(sa.copilot_workspace_count,0) as copilot_workspace_count,
    coalesce(sa.coderabbit_review_count,0) as coderabbit_review_count,
    coalesce(sa.coderabbit_body_count,  0) as coderabbit_body_count,
    coalesce(sa.cursor_coauth_count,    0) as cursor_coauth_count,
    coalesce(sa.gemini_review_count,    0) as gemini_review_count,
    coalesce(sa.gemini_coauth_count,    0) as gemini_coauth_count

from perf          p
join signals       s  using (repo_slug)
left join signal_agg sa using (repo_slug)
order by p.repo_slug
