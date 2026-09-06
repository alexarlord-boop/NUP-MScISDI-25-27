-- Rank each repo across 4 DORA proxy dimensions, then compute a composite score.
-- Higher deployment_frequency = better; lower lead_time/cfr/mttr = better (inverted).
-- Null proxies (e.g. no bug issues → null mttr) are treated as neutral (0.5).
-- Tiers use data-adaptive ntile(4) quartiles so each tier always contains exactly N/4 repos.
-- Fixed enterprise DORA thresholds (0.25/0.50/0.75) are inappropriate for OSS:
-- no OSS repo reaches the Elite boundary, collapsing 0 repos into Elite and 64% into Medium.
--
-- D-25 (2026-09-06): percent_rank() with `desc nulls last` does NOT produce a null
-- output for null-valued rows -- it ranks them as a single tied block placed at the
-- END of the DESC sequence, i.e. the HIGHEST rank (~0.98 for a small null group, ~0.70
-- for a large one), the opposite of "neutral 0.5". The `coalesce(lt_rank, 0.5)` below
-- was therefore dead code: lt_rank/cfr_rank/mttr_rank were never actually null by the
-- time they reached it. This silently inflated composite_score for any repo with zero
-- in-window PRs (null lead_time/CFR, ~0.985 instead of 0.5) or null MTTR (~0.697
-- instead of 0.5) -- 6 and 104 repositories respectively. facebook/flow (0 in-window
-- PRs) was the sample's #1-ranked repository purely from this artifact; corrected, it
-- ranks #7. Fix: rank each dimension only over its own non-null population, then
-- coalesce the genuinely-absent rank to 0.5 -- matching this file's own stated intent.
with df_ranked as (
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
        percent_rank() over (order by deployment_frequency) as df_rank
    from {{ ref('mart_dora_proxies') }}
),

lt_ranked as (
    select repo_slug, percent_rank() over (order by lead_time_p50_hours desc) as lt_rank_raw
    from {{ ref('mart_dora_proxies') }}
    where lead_time_p50_hours is not null
),

cfr_ranked as (
    select repo_slug, percent_rank() over (order by change_failure_rate_proxy desc) as cfr_rank_raw
    from {{ ref('mart_dora_proxies') }}
    where change_failure_rate_proxy is not null
),

mttr_ranked as (
    select repo_slug, percent_rank() over (order by mttr_p50_hours desc) as mttr_rank_raw
    from {{ ref('mart_dora_proxies') }}
    where mttr_p50_hours is not null
),

scored as (
    select
        d.*,
        coalesce(lt.lt_rank_raw,   0.5) as lt_rank,
        coalesce(c.cfr_rank_raw,  0.5) as cfr_rank,
        coalesce(m.mttr_rank_raw, 0.5) as mttr_rank,
        round(
            (
                d.df_rank
                + coalesce(lt.lt_rank_raw, 0.5)
                + coalesce(c.cfr_rank_raw, 0.5)
                + coalesce(m.mttr_rank_raw, 0.5)
            ) / 4.0,
            4
        ) as composite_score
    from df_ranked  d
    left join lt_ranked   lt using (repo_slug)
    left join cfr_ranked  c  using (repo_slug)
    left join mttr_ranked m  using (repo_slug)
)

select
    repo_slug,
    composite_score,
    case ntile(4) over (order by composite_score, repo_slug)
        when 4 then 'Elite'
        when 3 then 'High'
        when 2 then 'Medium'
        else        'Low'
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
order by composite_score desc, repo_slug
