-- Wide predictor feature table for RQ3 regression (Section 7.2 of proposal).
-- Joins structural + behavioral features for the 341-repo analysis sample.
--
-- Structural:
--   repo_age_months, contributor_count, log_stars, log_forks, lang_purity
--
-- Behavioral (computable from raw event tables):
--   pr_velocity        — PRs merged per month (activity level)
--   lead_time_cv       — CoV of PR cycle times (consistency of delivery)
--   release_regularity — 1 - CoV of inter-release gaps (cadence regularity; higher = more regular)
--   bug_rate           — closed bug issues per month
--   has_releases       — repo uses GitHub releases (binary)
--   pr_volume_cv       — CoV of monthly PR merge counts (cadence stability; proxy for revert/churn)
--   release_to_pr_ratio — releases / total PRs (continuous vs batch delivery model)

-- Window-restricted to the primary DORA window (dissertation Sec 3.4/3.7), matching
-- mart_dora_proxies' outcome window -- see D-37: before this fix, all four behavioral
-- predictors (lead_time_cv, release_regularity, bug_rate, pr_volume_cv) were computed
-- over the full unfiltered raw-table history (2021-06 to 2026-07, ~66 months) while the
-- outcome (composite_score) is computed over exactly the 24-month primary window, an
-- undisclosed predictor/outcome window mismatch. bug_rate's hardcoded "/24.0"
-- denominator additionally assumed a 24-month numerator it never had.
with lt_stats as (
    select
        repo_slug,
        count(*) as n_prs_lt,
        avg(date_diff('minute', created_at::timestamp, merged_at::timestamp) / 60.0)    as mean_lt_h,
        stddev(date_diff('minute', created_at::timestamp, merged_at::timestamp) / 60.0) as std_lt_h
    from raw.pull_requests
    where merged_at is not null and created_at is not null
      and merged_at::timestamp >= timestamp '{{ var("primary_window_start") }}'
      and merged_at::timestamp <  timestamp '{{ var("primary_window_end") }}'
    group by 1
),

lt_cv as (
    select
        repo_slug,
        n_prs_lt,
        case
            when mean_lt_h > 0 then round(std_lt_h / mean_lt_h, 4)
            else null
        end as lead_time_cv
    from lt_stats
),

release_gaps as (
    select
        repo_slug,
        date_diff(
            'day',
            lag(published_at::timestamp) over (partition by repo_slug order by published_at),
            published_at::timestamp
        ) as gap_days
    from raw.releases
    where published_at is not null
      and published_at::timestamp >= timestamp '{{ var("primary_window_start") }}'
      and published_at::timestamp <  timestamp '{{ var("primary_window_end") }}'
),

release_stats as (
    select
        repo_slug,
        count(*) as n_gaps,
        avg(gap_days)    as mean_gap,
        stddev(gap_days) as std_gap
    from release_gaps
    where gap_days is not null
    group by 1
),

release_regularity as (
    select
        repo_slug,
        -- higher = more regular cadence; 0 = perfectly irregular, 1 = perfectly regular
        case
            when mean_gap > 0 and n_gaps >= 2
                then round(1.0 - least(std_gap / mean_gap, 2.0) / 2.0, 4)
            else null
        end as release_regularity
    from release_stats
),

bug_stats as (
    select
        repo_slug,
        -- bugs closed per month over 24-month window
        round(count(*) / 24.0, 4) as bug_rate
    from raw.bug_issues
    where closed_at is not null
      and closed_at::timestamp >= timestamp '{{ var("primary_window_start") }}'
      and closed_at::timestamp <  timestamp '{{ var("primary_window_end") }}'
    group by 1
),

metadata as (
    select
        repo_slug,
        ecosystem,
        log(stars + 1)                                          as log_stars,
        log(forks + 1)                                          as log_forks,
        coalesce(external_tracker, false)                       as external_tracker,
        -- language purity: % of codebase in primary language (parsed from JSON)
        try_cast(
            json_extract_string(lang_pct_json,
                '$."' || primary_lang || '"'
            ) as double
        )                                                       as lang_purity,
        -- repo age in months from creation to end of observation window (2024-12-31)
        case
            when created_at_repo is not null
                then round(
                    date_diff('month', created_at_repo::date, date '2024-12-31'), 1
                )
            else null
        end                                                      as repo_age_months,
        contributor_count
    from raw.repo_metadata
    where repo_slug not in (
        {% for r in var('anchor_validation_repos') %}'{{ r }}'{{ "," if not loop.last }}{% endfor %}
    )
),

proxies as (
    select
        repo_slug,
        total_prs,
        total_releases,
        round(total_prs / 24.0, 4)                                            as pr_velocity,
        round(total_releases::double / nullif(total_prs, 0), 4)               as release_to_pr_ratio
    from {{ ref('mart_dora_proxies') }}
),

-- CoV of monthly PR merge counts — measures cadence stability
-- High CV = bursty delivery; low CV = consistent delivery rhythm
monthly_pr as (
    select
        repo_slug,
        date_trunc('month', merged_at::timestamp) as month,
        count(*)                                   as n_prs
    from {{ source('raw', 'pull_requests') }}
    where merged_at is not null
      and merged_at::timestamp >= timestamp '{{ var("primary_window_start") }}'
      and merged_at::timestamp <  timestamp '{{ var("primary_window_end") }}'
    group by 1, 2
),
pr_vol_cv as (
    select
        repo_slug,
        case
            when avg(n_prs) > 0 and count(*) >= 3
                then round(stddev(n_prs) / avg(n_prs), 4)
            else null
        end as pr_volume_cv
    from monthly_pr
    group by 1
)

select
    m.repo_slug,
    m.ecosystem,

    -- Structural
    m.repo_age_months,
    m.contributor_count,
    log(m.contributor_count + 1)                as log_contributors,
    m.log_stars,
    m.log_forks,
    m.lang_purity,
    m.external_tracker,

    -- Behavioral
    p.pr_velocity,
    lc.lead_time_cv,
    rr.release_regularity,
    coalesce(b.bug_rate, 0)                     as bug_rate,
    (p.total_releases > 0)                      as has_releases,
    pvc.pr_volume_cv,
    p.release_to_pr_ratio,

    -- Raw counts for reference
    p.total_prs,
    p.total_releases

from metadata              m
left join proxies          p   using (repo_slug)
left join lt_cv            lc  using (repo_slug)
left join release_regularity rr using (repo_slug)
left join bug_stats        b   using (repo_slug)
left join pr_vol_cv        pvc using (repo_slug)
order by m.repo_slug
