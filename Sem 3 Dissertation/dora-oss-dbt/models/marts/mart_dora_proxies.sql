with pr_metrics as (
    select
        repo_slug,
        count(*)                                                         as total_prs,
        median(cycle_hours)                                              as lead_time_p50_hours,
        sum(is_hotfix_label::integer)                                    as hotfix_prs
    from {{ ref('int_pr_lifecycle') }}
    group by repo_slug
),

release_metrics as (
    select
        repo_slug,
        sum(release_count)                                               as total_releases,
        avg(release_count)                                               as avg_releases_per_month,
        count(distinct month)                                            as months_with_releases
    from {{ ref('int_release_cadence') }}
    group by repo_slug
),

issue_metrics as (
    select
        repo_slug,
        count(*)                                                         as bug_issue_count,
        median(date_diff('hour', opened_at, closed_at))                  as mttr_p50_hours
    from {{ ref('stg_issues') }}
    group by repo_slug
),

-- All repo slugs seen in any of the three raw sources.
-- Using a union base ensures repos with 0 PRs (e.g. fastapi) are not excluded.
all_repos as (
    select distinct repo_slug from {{ ref('int_pr_lifecycle') }}
    union
    select distinct repo_slug from {{ ref('int_release_cadence') }}
    union
    select distinct repo_slug from {{ ref('stg_issues') }}
)

select
    a.repo_slug,

    -- Deployment Frequency: average GitHub releases per calendar month
    coalesce(r.avg_releases_per_month, 0)                                as deployment_frequency,
    coalesce(r.total_releases, 0)                                        as total_releases,
    coalesce(r.months_with_releases, 0)                                  as months_with_releases,

    -- Lead Time for Changes: median PR cycle time (hours) — null when no PRs
    p.lead_time_p50_hours,
    coalesce(p.total_prs, 0)                                             as total_prs,

    -- Change Failure Rate proxy: hotfix-labelled share of merged PRs
    round(
        coalesce(p.hotfix_prs, 0)::double / nullif(coalesce(p.total_prs, 0), 0),
        4
    )                                                                    as change_failure_rate_proxy,
    coalesce(p.hotfix_prs, 0)                                            as hotfix_prs,

    -- Time to Restore: median bug-issue resolution time (hours)
    i.mttr_p50_hours,
    coalesce(i.bug_issue_count, 0)                                       as bug_issue_count

from all_repos        a
left join pr_metrics      p using (repo_slug)
left join release_metrics r using (repo_slug)
left join issue_metrics   i using (repo_slug)
