select
    repo_slug,
    ecosystem,
    stars,
    forks,
    primary_lang,
    lang_pct_json,
    log(stars + 1)                          as log_stars,
    log(forks + 1)                          as log_forks,
    coalesce(external_tracker, false)       as external_tracker,
    tracker_key
from {{ source('raw', 'repo_metadata') }}
where repo_slug not in (
    {% for r in var('anchor_validation_repos') %}'{{ r }}'{{ "," if not loop.last }}{% endfor %}
  )
