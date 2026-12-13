#!/bin/bash
# run_batch.sh under a spending guard.  MAX_USD = hard limit agreed with the user; the guard stops at
# STOP_USD (default MAX_USD - 0.20) to leave headroom for in-flight calls and key-usage reporting lag.
#   MAX_USD=1.20 SPLIT=dev SELECTION=... bash run_with_budget.sh <EXP_NAME>
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
EXP="${1:?exp name}"; MAX_USD="${MAX_USD:?set MAX_USD}"
STOP_USD="${STOP_USD:-$(python3 -c "print(round($MAX_USD-0.20,2))")}"
EXP_DIR="$ROOT/runs/${SPLIT:?set SPLIT}/$EXP"
[ -e "$EXP_DIR" ] && { echo "refusing to overwrite $EXP_DIR"; exit 1; }
if [ -f "$ROOT/.env" ]; then set -a; . "$ROOT/.env"; set +a; fi
: "${OPENROUTER_API_KEY:?}"
"$ROOT/.venv/bin/python" "$ROOT/budget_guard.py" "$EXP_DIR" "$STOP_USD" "${POLL_S:-5}" & GP=$!
sleep 2
bash "$ROOT/run_batch.sh" "$EXP" || true
if [ -f "$EXP_DIR/BUDGET_STOPPED" ] || [ -f "$EXP_DIR/API_ERROR_STOPPED" ]; then
  echo "GUARD STOPPED THE RUN: $(cat "$EXP_DIR"/*_STOPPED)"
  "$ROOT/.venv/bin/python" "$ROOT/batch_report.py" "$EXP_DIR" > "$EXP_DIR/report.md" 2>&1 || true
fi
sleep 4; kill $GP 2>/dev/null || true
tail -3 "$EXP_DIR/budget_guard.log"
