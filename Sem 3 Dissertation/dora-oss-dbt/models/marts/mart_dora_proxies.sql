-- Primary DORA measurement window (dissertation §3.4 Sample). Only this mart
-- is window-restricted; int_pr_lifecycle/int_release_cadence/stg_issues stay
-- unfiltered so the ITS/AI-adoption path (mart_its_dataset) keeps its
-- deliberately extended range. See DECISIONS D-18.
with pr_metrics as (
    select
        repo_slug,
        count(*)                                                         as total_prs,
        median(cycle_hours)                                              as lead_time_p50_hours,
        sum(is_hotfix_label::integer)                                    as hotfix_prs
    from {{ ref('int_pr_lifecycle') }}
    where month >= date '{{ var("primary_window_start") }}'
      and month <  date '{{ var("primary_window_end") }}'
    group by repo_slug
),

release_metrics as (
    select
        repo_slug,
        sum(release_count)                                               as total_releases,
        count(distinct month)                                            as months_with_releases
    from {{ ref('int_release_cadence') }}
    where month >= date '{{ var("primary_window_start") }}'
      and month <  date '{{ var("primary_window_end") }}'
    group by repo_slug
),

window_length as (
    -- Calendar months in the primary window (24 for Jan2023-Dec2024). Used as
    -- Deployment Frequency's denominator -- see D-30 for why avg(release_count)
    -- (averaging only over release-ACTIVE months, since int_release_cadence has
    -- no zero-fill for inactive months) is not "per calendar month" as documented
    -- in dissertation.tex Sec 3.5, and inflated DF for the 328/341 repos with
    -- fewer than 24 active months.
    select date_diff(
        'month',
        date '{{ var("primary_window_start") }}',
        date '{{ var("primary_window_end") }}'
    ) as n_months
),

issue_metrics as (
    select
        repo_slug,
        count(*)                                                         as bug_issue_count,
        median(date_diff('hour', opened_at, closed_at))                  as mttr_p50_hours
    from {{ ref('stg_issues') }}
    where closed_at >= date '{{ var("primary_window_start") }}'
      and closed_at <  date '{{ var("primary_window_end") }}'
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

    -- Deployment Frequency: GitHub releases per calendar month across the
    -- whole primary window (fixed denominator, D-30) -- NOT per release-active
    -- month, which would inflate DF for repos with sparse, bursty releases.
    coalesce(r.total_releases, 0)::double / w.n_months                   as deployment_frequency,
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
cross join window_length  w
