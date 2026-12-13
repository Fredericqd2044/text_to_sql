#!/bin/bash
# Mini-Interact agent on ONE sample. METHOD=baseline (default) or METHOD=planpool.
# Needs: OPENROUTER_API_KEY exported; GT merged into $DATA (see notes below).
#   DATA defaults to the GT-merged file; the public file has empty sol_sql (cannot score).
# Usage: bash run_baseline_one.sh [START_INDEX]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
AGENT_DIR="$ROOT/BIRD-Interact/mini_interact/knowledge_based/mini_interact_agent"
DATA="${DATA:-$ROOT/data/mini-interact/mini_interact_with_gt.jsonl}"
IDX="${1:-0}"
METHOD="${METHOD:-baseline}"
OUT="$ROOT/runs/${METHOD}_one_$(date +%Y%m%d_%H%M%S)_idx${IDX}"
# Load secrets from .env without echoing them.
if [ -f "$ROOT/.env" ]; then set -a; . "$ROOT/.env"; set +a; fi
: "${OPENROUTER_API_KEY:?set OPENROUTER_API_KEY in $ROOT/.env}"
mkdir -p "$OUT"
cd "$AGENT_DIR"
START=$(date +%s)
PYTHONPATH="$AGENT_DIR" "$ROOT/.venv/bin/python" batch_run_bird_interact/main.py \
  --data_path "$DATA" \
  --output_path "$OUT/results.jsonl" \
  --mini_interact --method "$METHOD" \
  --start_index "$IDX" --limit 1 \
  --agent_model openrouter/qwen/qwen3.5-9b \
  --user_model openrouter/openai/gpt-6-luna \
  --user_sim_mode encoder_decoder --user_sim_prompt_version v2 \
  --user_patience_budget 6 --max_turns 60 \
  --num_threads 1 --user_num_threads 1 \
  --log_file "$OUT/experiment.log"
echo "wall_clock_seconds=$(( $(date +%s) - START ))" | tee "$OUT/latency.txt"
echo "Trace: $OUT/results.jsonl  (interaction_history)  Metrics: $OUT/results_metrics.json"
