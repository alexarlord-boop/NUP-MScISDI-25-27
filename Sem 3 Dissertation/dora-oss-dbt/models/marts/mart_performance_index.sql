-- Rank each repo across 4 DORA proxy dimensions, then compute a composite score.
-- Higher deployment_frequency = better; lower lead_time/cfr/mttr = better (inverted).
-- Null proxies (e.g. no bug issues → null mttr) are treated as neutral (0.5).
-- Tier boundaries: percentile-based, mirroring DORA's Elite/High/Medium/Low split.
-- This is an MVP ranking model only — not the final GMM clustering used in the thesis.
with ranked as (
    select
        repo_slug,
        deployment_frequency,
        lead_time_p50_hours,
        change_failure_rate_proxy,
        mttr_p50_hours,
        total_prs,
        total_releases,
        bug_issue_count,
        hotfix_prs,

        percent_rank() over (order by deployment_frequency)                          as df_rank,
        percent_rank() over (order by lead_time_p50_hours         desc nulls last)   as lt_rank,
        percent_rank() over (order by change_failure_rate_proxy   desc nulls last)   as cfr_rank,
        percent_rank() over (order by mttr_p50_hours              desc nulls last)   as mttr_rank

    from {{ ref('mart_dora_proxies') }}
),

scored as (
    select
        *,
        round(
            (
                df_rank
                + coalesce(lt_rank,   0.5)   -- null when repo has no PRs; treat as neutral
                + coalesce(cfr_rank,  0.5)
                + coalesce(mttr_rank, 0.5)
            ) / 4.0,
            4
        ) as composite_score
    from ranked
)

select
    repo_slug,
    composite_score,
    case
        when composite_score >= 0.75 then 'Elite'
        when composite_score >= 0.50 then 'High'
        when composite_score >= 0.25 then 'Medium'
        else                              'Low'
    end                        as performance_tier,
    deployment_frequency,
    round(lead_time_p50_hours, 1)           as lead_time_p50_hours,
    change_failure_rate_proxy,
    round(mttr_p50_hours, 1)                as mttr_p50_hours,
    total_prs,
    total_releases,
    bug_issue_count,
    hotfix_prs,
    round(df_rank,   3)                     as df_rank,
    round(lt_rank,   3)                     as lt_rank,
    round(cfr_rank,  3)                     as cfr_rank,
    round(mttr_rank, 3)                     as mttr_rank
from scored
order by composite_score desc
