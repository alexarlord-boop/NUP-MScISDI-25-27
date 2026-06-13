select
    repo_slug,
    number,
    created_at::timestamp as opened_at,
    merged_at::timestamp  as merged_at,
    labels,
    -- hotfix proxy: PR carries a failure/fix-related label
    list_contains(labels, 'hotfix')
        or list_contains(labels, 'fix')
        or list_contains(labels, 'bug')
        or list_contains(labels, 'regression') as is_hotfix_label
from {{ source('raw', 'pull_requests') }}
where merged_at is not null
