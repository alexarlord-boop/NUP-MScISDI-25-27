select
    repo_slug,
    number,
    created_at::timestamp as opened_at,
    closed_at::timestamp  as closed_at
from {{ source('raw', 'bug_issues') }}
where closed_at is not null
