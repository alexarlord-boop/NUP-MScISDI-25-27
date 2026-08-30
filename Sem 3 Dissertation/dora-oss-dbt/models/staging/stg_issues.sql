select
    repo_slug,
    number,
    created_at::timestamp as opened_at,
    closed_at::timestamp  as closed_at
from {{ source('raw', 'bug_issues') }}
where closed_at is not null
  and repo_slug not in (
    {% for r in var('anchor_validation_repos') %}'{{ r }}'{{ "," if not loop.last }}{% endfor %}
  )
