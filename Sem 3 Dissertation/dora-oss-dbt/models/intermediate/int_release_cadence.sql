select
    repo_slug,
    date_trunc('month', published_at) as month,
    count(*)                           as release_count
from {{ ref('stg_releases') }}
group by repo_slug, date_trunc('month', published_at)
