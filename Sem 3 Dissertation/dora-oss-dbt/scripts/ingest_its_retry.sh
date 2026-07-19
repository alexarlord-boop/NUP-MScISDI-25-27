#!/usr/bin/env bash
# Targeted re-ingest of 15 repos that failed the extended window run.
# These repos have pre_months ≥ 12 but post_months < 12 due to network outage
# or timeouts during the original extension run (ingest_its_extension.sh).
#
# Expected gain: 25 → ~40 ITS-eligible repos (threshold pre-registered at 30).
#
# Runtime: ~2-4 hours (15 repos × ~10 min avg for large repos).
# Safe to interrupt and re-run — will re-fetch all 15 regardless of prior state.
#
# After completion, dbt is rebuilt automatically.

set -e
cd "$(dirname "$0")/.."

source .env
export GITHUB_TOKEN

LOG="logs/its_retry.log"
mkdir -p logs

echo "[$(date)] Starting ITS retry run — 15 target repos" | tee "$LOG"

.venv/bin/python3 scripts/ingest.py \
  --window 2021-01-01 2026-06-30 \
  --repos \
    react-component/tooltip \
    supabase/supabase \
    redis/go-redis \
    JabRef/jabref \
    paritytech/jsonrpsee \
    DataDog/datadog-agent \
    prometheus/prometheus \
    gitbutlerapp/gitbutler \
    vibrantlabsai/ragas \
    DependencyTrack/dependency-track \
    foundry-rs/foundry \
    microsoft/TypeScript \
    typstyle-rs/typstyle \
    huggingface/transformers \
    kekingcn/kkFileView \
  2>&1 | tee -a "$LOG"

echo "" | tee -a "$LOG"
echo "[$(date)] Ingestion done. Running dbt..." | tee -a "$LOG"

.venv/bin/dbt run --profiles-dir . 2>&1 | tee -a "$LOG"

echo "" | tee -a "$LOG"
echo "[$(date)] Pipeline complete. Check ITS eligibility:" | tee -a "$LOG"
.venv/bin/python3 -c "
import duckdb
conn = duckdb.connect('data/warehouse.duckdb', read_only=True)
r = conn.execute('''
    SELECT
        sum(its_eligible)    AS eligible_12mo,
        sum(its_exploratory) AS exploratory_3mo,
        count(*)             AS total_repos
    FROM mart_its_dataset
    GROUP BY repo_slug
    HAVING count(*) > 1
''').fetchone()
# That query above doesn't do what we want; let's do it properly
rows = conn.execute('''
    SELECT
        sum(CASE WHEN its_eligible    THEN 1 ELSE 0 END) AS eligible,
        sum(CASE WHEN its_exploratory THEN 1 ELSE 0 END) AS exploratory
    FROM (
        SELECT repo_slug,
               bool_or(its_eligible)    AS its_eligible,
               bool_or(its_exploratory) AS its_exploratory
        FROM mart_its_dataset
        GROUP BY repo_slug
    )
''').fetchone()
print(f'ITS-eligible (≥12 pre+post): {rows[0]}')
print(f'ITS-exploratory (≥3 pre+post): {rows[1]}')
conn.close()
" 2>&1 | tee -a "$LOG"
