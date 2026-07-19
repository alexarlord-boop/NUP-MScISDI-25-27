#!/usr/bin/env bash
# Fetch ONLY the post-adoption window for supabase/supabase.
# The 2022-2024 pre-adoption data is already in the warehouse (pre_months=34).
# Fetching 2021-2026 times out because the repo is enormous.
# Narrow window (2025-01-01..2026-06-30) = 18 months vs 5.5 years → no timeout.
#
# Append mode: write_repo will DELETE only the 2025-2026 records before insert,
# so the existing 2022-2024 data is preserved. Result: pre=34 + post=18 → ITS-eligible.

set -e
cd "$(dirname "$0")/.."

source .env
export GITHUB_TOKEN

LOG="logs/its_supabase.log"
mkdir -p logs

echo "[$(date)] Supabase narrow-window fetch (2025-01-01..2026-06-30)" | tee "$LOG"

.venv/bin/python3 scripts/ingest.py \
  --window 2025-01-01 2026-06-30 \
  --repos supabase/supabase \
  2>&1 | tee -a "$LOG"

echo "" | tee -a "$LOG"
echo "[$(date)] Done. Run dbt separately when ready." | tee -a "$LOG"
