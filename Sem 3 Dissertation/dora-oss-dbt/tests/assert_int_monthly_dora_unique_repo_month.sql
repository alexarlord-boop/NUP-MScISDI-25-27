-- Singular dbt test: int_monthly_dora's grain is one row per (repo_slug, month).
-- No dbt_utils dependency available in this project, so this is a plain
-- group-by/having check instead of dbt_utils.unique_combination_of_columns.
-- dbt test convention: a test PASSES when this query returns zero rows.
select
    repo_slug,
    month,
    count(*) as n
from {{ ref('int_monthly_dora') }}
group by repo_slug, month
having count(*) > 1
