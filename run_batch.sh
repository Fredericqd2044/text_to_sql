#!/bin/bash
# Paired Baseline vs PLANPOOL experiment on one split.
#   SPLIT=dev  [SELECTION=splits/dev_pilot10.txt] bash run_batch.sh <EXP_NAME>
#   SPLIT=test ALLOW_TEST=1 bash run_batch.sh <EXP_NAME>          # final evaluation only
#   SPLIT=selfgt17 bash run_batch.sh <EXP_NAME>                    # legacy self-annotated subset
# Env knobs:
#   SELECTION  file with one instance_id per line (subset of the split, kept in file order)
#   METHODS    "baseline planpool" (default)   SEQUENTIAL=1 runs methods one after another
#   THREADS    API parallelism inside one process (default 4)
#   HARNESS_FIXES=1  pass --harness_fixes (shared fixes, harness_fixes.py) to every method
#   CODE_TAG   label of the agent code version (default harness-fixes-v1)
#   CODE_TREE  git tree hash BIRD-Interact/ must equal at HEAD (default: harness-fixes-v1 code); must be clean
#   PATIENCE   user patience budget (default 6); enters only the initial budget: 6 + 2*n_ambiguities + PATIENCE
# Identical for both methods: agent/user models, user-sim mode+prompt, patience (PATIENCE), max_turns 60,
# action costs, evaluator, data. Each method gets PRIVATE copies of the SQLite DB folders
# (main.py deletes/re-copies <db>.sqlite on every execute/submit; env actions inside one
# process are sequential). Raw per-turn traces are kept; DB copies are deleted afterwards.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
AGENT_DIR="$ROOT/BIRD-Interact/mini_interact/knowledge_based/mini_interact_agent"
SPLIT="${SPLIT:?set SPLIT=dev|test|selfgt17}"
METHODS="${METHODS:-baseline planpool}"
THREADS="${THREADS:-4}"; SEQUENTIAL="${SEQUENTIAL:-0}"; SELECTION="${SELECTION:-}"
CODE_TAG="${CODE_TAG:-harness-fixes-v1}"
CODE_TREE="${CODE_TREE:-51d69f4902c57a5fc427bfe0ffbeebe2abb15624}"
PATIENCE="${PATIENCE:-6}"; [[ "$PATIENCE" =~ ^[0-9]+$ ]] || { echo "PATIENCE must be a non-negative integer"; exit 1; }
HARNESS_FIXES="${HARNESS_FIXES:-0}"; HFX_ARG=""; [ "$HARNESS_FIXES" = "1" ] && HFX_ARG="--harness_fixes"
EXP="${1:?usage: SPLIT=... bash run_batch.sh <EXP_NAME>}"
EXP_DIR="$ROOT/runs/$SPLIT/$EXP"
[ -e "$EXP_DIR" ] && { echo "refusing to overwrite $EXP_DIR"; exit 1; }

case "$SPLIT" in
  dev)  DATASET="$ROOT/data/mini-interact/mini_interact_dev.jsonl";  SUMS=checkpoints/official_splits.sha256 ;;
  test) DATASET="$ROOT/data/mini-interact/mini_interact_test.jsonl"; SUMS=checkpoints/official_splits.sha256
        [ "${ALLOW_TEST:-0}" = "1" ] || { echo "test split is reserved for final evaluation: set ALLOW_TEST=1 deliberately"; exit 1; } ;;
  selfgt17) DATASET="$ROOT/data/mini-interact/mini_interact_selfgt17.jsonl"; SUMS=checkpoints/selfgt17_frozen.sha256 ;;
  *) echo "unknown SPLIT=$SPLIT"; exit 1 ;;
esac

# 1) freeze checks: dataset hashes, DB template hashes, clean tagged agent code
( cd "$ROOT" && shasum -a 256 -c "$SUMS" >/dev/null 2>&1 ) || { echo "dataset hash mismatch ($SUMS)"; exit 1; }
( cd "$ROOT" && shasum -a 256 -c checkpoints/db_templates.sha256 >/dev/null 2>&1 ) || { echo "DB template/KB hash mismatch"; exit 1; }
# BIRD-Interact/ is tracked by the outer repo (its own .git was retired to BIRD-Interact.git.bak).
# CODE_TREE pins the exact agent code: git tree hash of BIRD-Interact/ at HEAD, which must be committed and clean.
# 51d69f49... = harness-fixes-v1 code (identical .py files; differs only by an unused .env.example + empty README).
( cd "$ROOT" && git diff --quiet HEAD -- BIRD-Interact && [ -z "$(git status --porcelain --untracked-files=no -- BIRD-Interact)" ] \
  && [ "$(git rev-parse HEAD:BIRD-Interact)" = "$CODE_TREE" ] ) \
  || { echo "agent code (BIRD-Interact/) is not the clean, pinned tree $CODE_TREE ($CODE_TAG)"; exit 1; }

# 2) secrets (never echoed)
if [ -f "$ROOT/.env" ]; then set -a; . "$ROOT/.env"; set +a; fi
: "${OPENROUTER_API_KEY:?set OPENROUTER_API_KEY in $ROOT/.env}"

mkdir -p "$EXP_DIR"
# 3) materialize the exact sample list (subset of the frozen split, selection order kept)
SUBSET="$EXP_DIR/dataset.jsonl"
"$ROOT/.venv/bin/python" -I - "$DATASET" "$SELECTION" "$SUBSET" <<'PY'
import json, sys
src, sel, out = sys.argv[1], sys.argv[2], sys.argv[3]
recs = {json.loads(l)["instance_id"]: l for l in open(src)}
ids = [l.strip() for l in open(sel) if l.strip()] if sel else list(recs)
missing = [i for i in ids if i not in recs]
if missing: sys.exit(f"selection ids not in split: {missing}")
if len(set(ids)) != len(ids): sys.exit("duplicate ids in selection")
open(out, "w").write("".join(recs[i] if recs[i].endswith("\n") else recs[i] + "\n" for i in ids))
print(f"{len(ids)} samples")
PY
chmod 444 "$SUBSET"
DBS=$("$ROOT/.venv/bin/python" -I -c "import json,sys;print(' '.join(sorted({json.loads(l)['selected_database'] for l in open(sys.argv[1])})))" "$SUBSET")
cat > "$EXP_DIR/config.txt" <<CFG
exp=$EXP split=$SPLIT
source=$(basename "$DATASET") sha256=$(shasum -a 256 "$DATASET" | cut -d' ' -f1)
selection=${SELECTION:-<all>} subset_sha256=$(shasum -a 256 "$SUBSET" | cut -d' ' -f1)
code_tag=$CODE_TAG code_tree=$CODE_TREE repo_commit=$(cd "$ROOT" && git rev-parse HEAD)
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
harness_fixes=$HARNESS_FIXES
patience=$PATIENCE max_turns=60 threads=$THREADS methods=$METHODS sequential=$SEQUENTIAL
dbs=$DBS
started=$(date -u +%FT%TZ)
CFG

run_method() {
  local M="$1" D="$EXP_DIR/$1"
  mkdir -p "$D/data/mini-interact"
  for db in $DBS; do cp -R "$ROOT/data/mini-interact/$db" "$D/data/mini-interact/"; done   # private DB copies
  cp "$SUBSET" "$D/data/mini-interact/dataset.jsonl"
  local T0; T0=$(date +%s)
  ( cd "$AGENT_DIR" && PYTHONPATH="$AGENT_DIR" "$ROOT/.venv/bin/python" batch_run_bird_interact/main.py \
      --data_path "$D/data/mini-interact/dataset.jsonl" --output_path "$D/results.jsonl" \
      --mini_interact --method "$M" --start_index 0 $HFX_ARG \
      --agent_model openrouter/qwen/qwen3.5-9b --user_model openrouter/openai/gpt-6-luna \
      --user_sim_mode encoder_decoder --user_sim_prompt_version v2 \
      --user_patience_budget "$PATIENCE" --max_turns 60 \
      --num_threads "$THREADS" --user_num_threads "$THREADS" \
      --log_file "$D/experiment.log" ) > "$D/stdout.log" 2>&1 || echo "main.py exited non-zero for $M (see $D/stdout.log)"
  echo "wall_clock_seconds=$(( $(date +%s) - T0 ))" > "$D/latency.txt"
  rm -rf "$D/data/mini-interact/"*/     # drop DB copies (reproducible from templates); traces kept
}

if [ "$SEQUENTIAL" = "1" ]; then
  for M in $METHODS; do run_method "$M"; done
else
  for M in $METHODS; do run_method "$M" & done; wait
fi
echo "finished=$(date -u +%FT%TZ)" >> "$EXP_DIR/config.txt"
"$ROOT/.venv/bin/python" "$ROOT/batch_report.py" "$EXP_DIR" | tee "$EXP_DIR/report.md"
