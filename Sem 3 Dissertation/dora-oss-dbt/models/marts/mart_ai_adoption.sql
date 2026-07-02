-- RQ4: AI-signal adoption joined with DORA performance.
--
-- ai_tier:
--   1 = high-confidence (bot reviewer: coderabbitai[bot], copilot-review[bot])
--   2 = broad (PR body boilerplate: "Summary by CodeRabbit", Copilot PR text)
--   null = no signal detected

with perf as (
    select *
    from {{ ref('mart_performance_index') }}
),

signals as (
    select
        repo_slug,
        ai_tier,
        ai_adoption_month,
        -- months from repo creation to first AI signal (NULL if no signal)
        case
            when ai_adoption_month is not null and created_at_repo is not null
                then date_diff(
                    'month',
                    created_at_repo::date,
                    (ai_adoption_month || '-01')::date
                )
            else null
        end as months_to_ai_adoption
    from raw.repo_metadata
),

signal_counts as (
    select
        repo_slug,
        signal_key,
        tier,
        match_count,
        adoption_month
    from raw.ai_signals
    where match_count > 0
),

-- Pivot signal types into columns for easier analysis
pivoted as (
    select
        repo_slug,
        max(case when signal_key = 'coderabbit_review' then match_count else 0 end) as coderabbit_review_count,
        max(case when signal_key = 'copilot_review'    then match_count else 0 end) as copilot_review_count,
        max(case when signal_key = 'coderabbit_body'   then match_count else 0 end) as coderabbit_body_count,
        max(case when signal_key = 'copilot_body'      then match_count else 0 end) as copilot_body_count,
        min(case when signal_key = 'coderabbit_review' then adoption_month end)     as coderabbit_review_first,
        min(case when signal_key = 'copilot_review'    then adoption_month end)     as copilot_review_first,
        min(case when signal_key = 'coderabbit_body'   then adoption_month end)     as coderabbit_body_first,
        min(case when signal_key = 'copilot_body'      then adoption_month end)     as copilot_body_first
    from raw.ai_signals
    group by 1
)

select
    p.repo_slug,
    p.ecosystem,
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
    (s.ai_tier is not null)     as has_ai_signal,
    (s.ai_tier = 1)             as is_tier1_ai,

    -- Per-signal counts and earliest dates
    pv.coderabbit_review_count,
    pv.copilot_review_count,
    pv.coderabbit_body_count,
    pv.copilot_body_count,
    pv.coderabbit_review_first,
    pv.copilot_review_first,
    pv.coderabbit_body_first,
    pv.copilot_body_first

from perf          p
join signals       s  using (repo_slug)
left join pivoted  pv using (repo_slug)
order by p.repo_slug
