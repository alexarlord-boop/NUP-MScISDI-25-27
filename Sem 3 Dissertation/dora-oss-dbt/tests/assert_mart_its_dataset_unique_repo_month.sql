-- Singular dbt test: mart_its_dataset's grain is one row per (repo_slug, month),
-- same reasoning as assert_int_monthly_dora_unique_repo_month.sql. A duplicate
-- here would silently double-count observations in every ITS regression
-- (D-56's its_slope_significance.csv and every its_clustered_se.csv entry).
select
    repo_slug,
    month,
    count(*) as n
from {{ ref('mart_its_dataset') }}
group by repo_slug, month
having count(*) > 1
