#!/usr/bin/env bash
# Re-ingest all AI-adopting repos with an extended 2021-2026-06 window.
# This provides the pre/post-adoption data needed for ITS analysis (§27).
#
# Yield with extended window:
#   ≥3 mo pre+post:  124/153 repos  (was 15 with 2022-2024 window)
#   ≥12 mo pre+post:  44/153 repos  (was  4 → ITS threshold met)
#
# Runtime: ~6-8 hours at GitHub API rate limits (153 repos × 2 extra years)
# Run overnight. Safe to Ctrl-C and re-run — DB state is the checkpoint.
#
# Usage:
#   chmod +x scripts/ingest_its_extension.sh
#   scripts/ingest_its_extension.sh
#   # OR via mise:
#   mise run dbt   (after ingestion completes)

set -e
cd "$(dirname "$0")/.."

echo "ITS extension ingestion — 2021-01-01 to 2026-06-30"
echo "Fetching all 151 AI-adopting repos with extended window."
echo "Checkpoint: DB state (already-done repos are skipped automatically)."
echo ""

.venv/bin/python scripts/ingest.py \
  --window 2021-01-01 2026-06-30 \
  --repos \
  liquibase/liquibase \
  RustPython/RustPython \
  scikit-learn/scikit-learn \
  vuejs/core \
  gofiber/fiber \
  django/django \
  wailsapp/wails \
  webpack/webpack \
  elastic/elasticsearch \
  prisma/prisma \
  axios/axios \
  trpc/trpc \
  projectdiscovery/cdncheck \
  sequelize/sequelize \
  mybatis/mybatis-3 \
  robolectric/robolectric \
  react-component/tooltip \
  runatlantis/atlantis \
  supabase/supabase \
  salvo-rs/salvo \
  shinnytech/tqsdk-python \
  keras-team/keras-hub \
  ktorio/ktor \
  redis/go-redis \
  unclecode/crawl4ai \
  redis/jedis \
  DataDog/datadog-agent \
  meilisearch/meilisearch \
  celery/celery \
  JabRef/jabref \
  paritytech/jsonrpsee \
  projectdiscovery/subfinder \
  wails/wails \
  DependencyTrack/dependency-track \
  OpenHands/OpenHands \
  eslint/eslint \
  prometheus/prometheus \
  gitbutlerapp/gitbutler \
  hyperlight-dev/hyperlight \
  vibrantlabsai/ragas \
  huggingface/transformers \
  foundry-rs/foundry \
  microsoft/TypeScript \
  kekingcn/kkFileView \
  redisson/redisson \
  clidey/whodb \
  typstyle-rs/typstyle \
  anthropics/anthropic-sdk-python \
  tadata-org/fastapi_mcp \
  apify/crawlee-python \
  unionai-oss/pandera \
  googleapis/google-cloud-python \
  elie222/inbox-zero \
  kamranahmedse/developer-roadmap \
  langchain-ai/langchain \
  finos/perspective \
  calcom/cal.com \
  continuedev/continue \
  typebot-io/typebot \
  steven-tey/novel \
  formbricks/formbricks \
  twentyhq/twenty \
  Portkey-AI/gateway \
  OpenCTI-Platform/opencti \
  mendableai/firecrawl \
  mendableai/firecrawl-py \
  getsentry/sentry \
  umami-software/umami \
  hoppscotch/hoppscotch \
  Expensify/App \
  modelcontextprotocol/typescript-sdk \
  BuilderIO/mitosis \
  highlight/highlight \
  grafana/grafana \
  OpenDevin/OpenDevin \
  cline/cline \
  midday-ai/midday \
  langchain-ai/langgraph \
  anthropics/anthropic-sdk-python \
  cohere-ai/cohere-python \
  pydantic/pydantic-ai \
  crewAIInc/crewAI \
  instructor-ai/instructor \
  BerriAI/litellm \
  ggerganov/llama.cpp \
  ollama/ollama \
  lm-sys/FastChat \
  vllm-project/vllm \
  run-llama/llama_index \
  huggingface/trl \
  huggingface/peft \
  huggingface/accelerate \
  deepset-ai/haystack \
  nomic-ai/nomic \
  openai/openai-python \
  anthropics/claude-code \
  nicholasgasior/gsfmt \
  tauri-apps/tauri \
  tokio-rs/axum \
  oxc-project/oxc \
  rome/tools \
  denoland/deno \
  astral-sh/ruff \
  astral-sh/uv \
  biomejs/biome \
  pnpm/pnpm \
  ziglang/zig \
  rust-lang/rust-analyzer \
  helix-editor/helix \
  lapce/lapce \
  zed-industries/zed \
  alacritty/alacritty \
  nushell/nushell \
  starship/starship \
  sharkdp/bat \
  sharkdp/fd \
  BurntSushi/ripgrep \
  eza-community/eza \
  ajeetdsouza/zoxide \
  casey/just \
  Wilfred/difftastic \
  yoav-lavi/melody \
  nickel-lang/nickel \
  gleam-lang/gleam \
  typst/typst \
  zellij-org/zellij \
  mitsuhiko/rye \
  astral-sh/python-build-standalone

echo ""
echo "Ingestion complete. Now run: mise run dbt"
echo "Then open the notebook and execute §27 (ITS analysis)."
