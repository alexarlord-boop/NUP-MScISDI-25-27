-- Analysis-ready table: DORA proxies joined with repo metadata.
-- Used as the input for GMM clustering and LASSO regression in the Jupyter notebooks.
-- N=341 repos; external_tracker flags repos using JIRA (CAMEL/FLINK/HBASE/HHH) or Trac (django/cyberduck) — null MTTR by construction.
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
-- Secondary sort key (D-20/item 9, hardened D-21): 144/341 repos share an
-- exact tied composite_score. Without a tiebreaker, row order feeding
-- LassoCV's unshuffled CV folds, train_test_split's stratified split, and
-- GaussianMixture.fit_predict isn't guaranteed stable across rebuilds, even
-- with fixed random_state values. repo_slug is a verified-unique key, so this
-- makes the row order -- and everything computed from it -- fully
-- deterministic. The D-30 full pipeline recompute (and every full recompute
-- since: D-37, D-42, D-47, D-48) ran `dbt run` fresh against this already-
-- fixed SQL, so the currently-committed LASSO/RF/GMM numbers in claims.yaml
-- already reflect the deterministic row order -- this is not an open item.
-- (The separate D-16 pre-submission data refresh -- pulling fresher calendar
-- data closer to submission -- is unrelated and still pending; see
-- ROADMAP.md Phase 4.)
order by pi.composite_score desc, p.repo_slug
