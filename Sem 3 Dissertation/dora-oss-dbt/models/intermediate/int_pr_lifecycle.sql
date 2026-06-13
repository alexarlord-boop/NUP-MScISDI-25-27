select
    repo_slug,
    number,
    opened_at,
    merged_at,
    date_diff('hour', opened_at, merged_at) as cycle_hours,
    date_trunc('month', merged_at)           as month,
    is_hotfix_label
from {{ ref('stg_pull_requests') }}
-- drop negative cycles (data anomalies: merged_at < created_at in rare API edge cases)
where date_diff('hour', opened_at, merged_at) >= 0
