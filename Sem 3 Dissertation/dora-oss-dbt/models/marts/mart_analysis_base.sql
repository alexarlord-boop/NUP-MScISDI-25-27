-- Analysis-ready table: DORA proxies joined with repo metadata.
-- Used as the input for GMM clustering and LASSO regression in the Jupyter notebooks.
-- N=300 repos; external_tracker flags repos using JIRA (CAMEL/FLINK/HBASE/HHH) or Trac (django/cyberduck) — null MTTR by construction.
select
    p.repo_slug,

    -- Performance index (MVP linear ranking — GMM tiers computed in Python)
    pi.composite_score,
    pi.performance_tier,
    pi.df_rank,
    pi.lt_rank,
    pi.cfr_rank,
    pi.mttr_rank,

    -- Raw DORA proxies
    p.deployment_frequency,
    p.lead_time_p50_hours,
    p.change_failure_rate_proxy,
    p.mttr_p50_hours,
    p.total_prs,
    p.total_releases,
    p.bug_issue_count,
    p.hotfix_prs,

    -- Repo covariates
    m.ecosystem,
    m.stars,
    m.forks,
    m.log_stars,
    m.log_forks,
    m.primary_lang,
    m.external_tracker,
    m.tracker_key

from {{ ref('mart_dora_proxies') }}      p
join {{ ref('mart_performance_index') }} pi using (repo_slug)
join {{ ref('stg_repo_metadata') }}      m  using (repo_slug)
order by pi.composite_score desc
