select
    repo_slug,
    tag_name,
    published_at::timestamp as published_at
from {{ source('raw', 'releases') }}
