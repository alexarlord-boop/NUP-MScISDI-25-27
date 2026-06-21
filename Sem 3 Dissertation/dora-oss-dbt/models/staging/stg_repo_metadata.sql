select
    repo_slug,
    ecosystem,
    stars,
    forks,
    primary_lang,
    lang_pct_json,
    log(stars + 1)  as log_stars,
    log(forks + 1)  as log_forks
from {{ source('raw', 'repo_metadata') }}
