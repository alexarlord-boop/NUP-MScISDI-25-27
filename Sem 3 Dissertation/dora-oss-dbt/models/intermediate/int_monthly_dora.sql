-- Monthly DORA time series per repo — foundation for ITS analysis (§27).
--
-- Each row = one repo × one calendar month.
-- All four DORA proxy dimensions:
--   df_monthly        — releases that month
--   lt_p50_hours      — median PR cycle time (hours) that month; NULL if no PRs
--   cfr_monthly       — hotfix PRs / total PRs that month
--   mttr_p50_hours    — median bug issue resolution time (hours); NULL if no closed issues
--   pr_count          — raw PR volume (for weighting / stability checks)
--   issue_count       — raw closed bug issue count

with months as (
    -- Spine: all repo × month combinations with at least one event.
    -- PRs are the most granular, so they drive the spine.
    select distinct
        repo_slug,
        date_trunc('month', merged_at) as month
    from {{ ref('int_pr_lifecycle') }}

    union

    select distinct
        repo_slug,
        month
    from {{ ref('int_release_cadence') }}
),

pr_monthly as (
    select
        repo_slug,
        date_trunc('month', merged_at)                    as month,
        count(*)                                          as pr_count,
        median(cycle_hours)                               as lt_p50_hours,
        sum(is_hotfix_label::integer)                     as hotfix_count,
        round(
            sum(is_hotfix_label::integer)::double / count(*),
            4
        )                                                 as cfr_monthly
    from {{ ref('int_pr_lifecycle') }}
    group by 1, 2
),

release_monthly as (
    select
        repo_slug,
        month,
        sum(release_count) as df_monthly
    from {{ ref('int_release_cadence') }}
    group by 1, 2
),

issue_monthly as (
    select
        repo_slug,
        date_trunc('month', closed_at)                    as month,
        count(*)                                          as issue_count,
        median(date_diff('hour', opened_at, closed_at))   as mttr_p50_hours
    from {{ ref('stg_issues') }}
    group by 1, 2
)

select
    m.repo_slug,
    m.month,

    -- Deployment Frequency
    coalesce(r.df_monthly, 0)          as df_monthly,

    -- Lead Time (null = no PRs that month)
    p.lt_p50_hours,

    -- Change Failure Rate (null = no PRs that month)
    p.cfr_monthly,

    -- MTTR (null = no closed bug issues that month)
    i.mttr_p50_hours,

    -- Raw event counts for stability filtering
    coalesce(p.pr_count, 0)            as pr_count,
    coalesce(i.issue_count, 0)         as issue_count

from months             m
left join pr_monthly    p using (repo_slug, month)
left join release_monthly r using (repo_slug, month)
left join issue_monthly i using (repo_slug, month)
order by m.repo_slug, m.month
