-- ITS (Interrupted Time Series) analysis dataset — RQ4 inferential analysis.
--
-- Each row = one repo × one calendar month, with treatment indicators.
-- Design follows Bernal et al. (2017) segmented regression ITS:
--
--   Y_t = β₀ + β₁·time + β₂·treated + β₃·time_after + ε_t
--
-- Where:
--   time        — month index from each repo's own first observation (removes
--                 cross-repo time heterogeneity; use month_abs for shared calendar)
--   treated     — 1 if month ≥ adoption month, 0 otherwise (level change)
--   time_after  — months since adoption (0 if pre-treatment; slope change)
--
-- Eligibility filter (pre-registered):
--   ≥ 12 months pre-adoption AND ≥ 3 months post-adoption within observation window.
--   The full spine is retained for exploratory analysis; the `its_eligible` flag
--   marks rows belonging to repos that meet the inferential threshold.
--
-- NOTE: Run `mise run ingest-window -- 2021-01-01 2026-06-30` + `mise run dbt`
-- before using this model. With the default 2022–2024 window only ~15 repos
-- have enough post-adoption months; the extended window yields 44 repos at
-- the ≥12 pre+post threshold and 124 repos at ≥3 pre+post.

with adoption as (
    select
        repo_slug,
        earliest_signal_month,
        (earliest_signal_month || '-01')::date as adoption_date
    from {{ ref('mart_ai_adoption') }}
    where earliest_signal_month is not null
),

monthly as (
    select * from {{ ref('int_monthly_dora') }}
),

-- Attach adoption timing to each repo × month row
joined as (
    select
        m.repo_slug,
        m.month,
        m.df_monthly,
        m.lt_p50_hours,
        m.cfr_monthly,
        m.mttr_p50_hours,
        m.pr_count,
        m.issue_count,
        a.adoption_date,
        a.earliest_signal_month,

        -- Treatment indicators
        case when a.adoption_date is null then 0
             when m.month >= a.adoption_date then 1
             else 0
        end                                                       as treated,

        case when a.adoption_date is not null and m.month >= a.adoption_date
             then date_diff('month', a.adoption_date, m.month::date)
             else 0
        end                                                       as time_after,

        -- Signed relative-time index (months since adoption; negative = pre,
        -- 0 = adoption month, positive = post), unconditional on treated —
        -- for event-study / staggered-adoption robustness checks only. Null
        -- for repos with no detected adoption (never-treated, not in the
        -- its_eligible sample by construction, see eligibility CTE below).
        case when a.adoption_date is not null
             then date_diff('month', a.adoption_date, m.month::date)
             else null
        end                                                       as rel_month,

        -- Calendar month index (shared across repos; use for panel regressions)
        date_diff(
            'month',
            min(m.month) over (partition by m.repo_slug),
            m.month
        )                                                         as time_repo,

        -- Absolute calendar month index from 2021-01-01
        date_diff('month', date '2021-01-01', m.month::date)     as month_abs

    from monthly m
    left join adoption a using (repo_slug)
),

-- Eligibility: count pre/post months per adopting repo
eligibility as (
    select
        repo_slug,
        sum(case when treated = 0 and adoption_date is not null then 1 else 0 end) as pre_months,
        sum(case when treated = 1 then 1 else 0 end)                               as post_months
    from joined
    group by 1
)

select
    j.*,
    e.pre_months,
    e.post_months,

    -- Inferential eligibility (pre-registered: ≥12 pre AND ≥12 post)
    case when e.pre_months >= 12 and e.post_months >= 12 then true else false
    end                                                           as its_eligible,

    -- Exploratory eligibility (≥3 pre AND ≥3 post — broader set)
    case when e.pre_months >= 3 and e.post_months >= 3 then true else false
    end                                                           as its_exploratory

from joined j
left join eligibility e using (repo_slug)
order by j.repo_slug, j.month
