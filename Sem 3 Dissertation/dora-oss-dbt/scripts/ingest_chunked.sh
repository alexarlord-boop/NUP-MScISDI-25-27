#!/usr/bin/env bash
# Fetch supabase and DataDog quarter-by-quarter to avoid Search API timeouts.
# Each 3-month slice has far fewer PRs → no deep bisection → fast responses.
# Append mode preserves existing pre-adoption data on each call.
# After all chunks, dbt is rebuilt once.

set -e
cd "$(dirname "$0")/.."

source .env
export GITHUB_TOKEN

LOG="logs/its_chunked.log"
mkdir -p logs

REPOS="supabase/supabase DataDog/datadog-agent"
QUARTERS=(
  "2025-01-01 2025-03-31"
  "2025-04-01 2025-06-30"
  "2025-07-01 2025-09-30"
  "2025-10-01 2025-12-31"
  "2026-01-01 2026-03-31"
  "2026-04-01 2026-06-30"
)

echo "[$(date)] Chunked ingest — supabase + DataDog, 6 quarters" | tee "$LOG"

for WINDOW in "${QUARTERS[@]}"; do
  START=$(echo "$WINDOW" | cut -d' ' -f1)
  END=$(echo   "$WINDOW" | cut -d' ' -f2)
  echo "" | tee -a "$LOG"
  echo "[$(date)] Quarter $START → $END" | tee -a "$LOG"
  .venv/bin/python3 scripts/ingest.py \
    --window "$START" "$END" \
    --repos $REPOS \
    2>&1 | tee -a "$LOG"
done

echo "" | tee -a "$LOG"
echo "[$(date)] All quarters done. Rebuilding dbt..." | tee -a "$LOG"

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
