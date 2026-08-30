select
    repo_slug,
    tag_name,
    published_at::timestamp as published_at
from {{ source('raw', 'releases') }}
where repo_slug not in (
    {% for r in var('anchor_validation_repos') %}'{{ r }}'{{ "," if not loop.last }}{% endfor %}
  )
