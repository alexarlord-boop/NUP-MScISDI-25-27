select
    repo_slug,
    number,
    created_at::timestamp as opened_at,
    merged_at::timestamp  as merged_at,
    labels,
    -- hotfix proxy: PR carries a failure/fix-related label. Case-insensitive
    -- substring family match (bug/fix/regress), not exact-string equality --
    -- see D-37 (dissertation Sec 3.5/6.6). The old exact-match rule (still
    -- documented in DECISIONS.md's history for provenance) matched only
    -- 3,128 primary-window PRs, 98.4% of it the single literal string "bug";
    -- this rule matches label families actually used in the sample
    -- (kind/bug, Type: Bug, T-bug, kind/bugfix, etc.), 13,661 PRs, verified
    -- against a direct warehouse query before this change was made.
    len(list_filter(labels, x -> lower(x) like '%bug%'
                              or lower(x) like '%fix%'
                              or lower(x) like '%regress%')) > 0 as is_hotfix_label
from {{ source('raw', 'pull_requests') }}
where merged_at is not null
  and repo_slug not in (
    {% for r in var('anchor_validation_repos') %}'{{ r }}'{{ "," if not loop.last }}{% endfor %}
  )
