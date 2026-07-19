#!/usr/bin/env bash
# Narrow-window append fetch for the 3 repos that timed out on the full 5.5-year window.
# Each repo already has 2022-2024 pre-adoption data in the warehouse.
# We fetch ONLY 2025-01-01..2026-06-30 (18 months) to get post-adoption records.
# write_repo append mode (triggered by --repos) deletes only the overlapping window
# before insert, so pre-adoption data is preserved.
#
# supabase/supabase  adopted 2024-11  pre=34  → need post data
# DataDog/datadog-agent  adopted 2025-04  pre=36  → need post data
# foundry-rs/foundry  adopted 2025-06  pre=36  → need post data

set -e
cd "$(dirname "$0")/.."

source .env
export GITHUB_TOKEN

LOG="logs/its_narrow_retry.log"
mkdir -p logs

echo "[$(date)] Narrow-window retry (2025-01-01..2026-06-30) for 3 timed-out repos" | tee "$LOG"

.venv/bin/python3 scripts/ingest.py \
  --window 2025-01-01 2026-06-30 \
  --repos \
    supabase/supabase \
    DataDog/datadog-agent \
    foundry-rs/foundry \
  2>&1 | tee -a "$LOG"

echo "" | tee -a "$LOG"
echo "[$(date)] Ingestion done. Rebuilding dbt..." | tee -a "$LOG"

.venv/bin/dbt run --profiles-dir . 2>&1 | tee -a "$LOG"

echo "" | tee -a "$LOG"
echo "[$(date)] Final ITS eligibility:" | tee -a "$LOG"
.venv/bin/python3 -c "
import duckdb
conn = duckdb.connect('data/warehouse.duckdb', read_only=True)
rows = conn.execute('''
    SELECT
        sum(CASE WHEN its_eligible    THEN 1 ELSE 0 END) AS eligible,
        sum(CASE WHEN its_exploratory THEN 1 ELSE 0 END) AS exploratory
    FROM (
        SELECT repo_slug,
               bool_or(its_eligible)    AS its_eligible,
               bool_or(its_exploratory) AS its_exploratory
        FROM mart_its_dataset GROUP BY repo_slug
    )
''').fetchone()
print(f'ITS-eligible  (>=12 pre+post): {rows[0]}')
print(f'ITS-exploratory (>=3 pre+post): {rows[1]}')
conn.close()
" 2>&1 | tee -a "$LOG"
