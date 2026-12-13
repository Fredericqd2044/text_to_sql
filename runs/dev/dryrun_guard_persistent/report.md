# Batch report: dryrun_guard_persistent

```
exp=dryrun_guard_persistent split=dev
source=mini_interact_dev.jsonl sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
selection=splits/dev_pilot10.txt subset_sha256=5b07a4e57df335b80466c620ea6deec259380c1a02c6b779f6271c6d079e2841
code_tag=planpool-impl-v1 commit=b00b4486e52b6e3b544350c25ea4163ba4a55afd
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
patience=6 max_turns=60 threads=4 methods=baseline planpool sequential=0
dbs=alien archeology crypto disaster gaming insider museum vaccine
started=2026-12-12T21:57:00Z
finished=2026-12-12T21:59:14Z
```

Reference source: OFFICIAL (teammate-provided official Mini-Interact GT)
gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself, or known data defects (splits/split_validation.json); success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv

| metric | baseline | planpool |
|---|---|---|
| n | 10 | 10 |
| INVALID (API error in trace) / unfinished | 0 / 10 | 0 / 10 |
| success rate | 0.000 (0) | 0.000 (0) |
| success rate (GT-evaluable only) | 0.000 (n=10) | 0.000 (n=10) |
| mean questions to user | 0.00 | 0.00 |
| mean ambiguity recall (encoder proxy) | 0.000 | 0.000 |
| mean turns | 0.0 | 1.0 |
| mean budget used | 0.0 | 0.0 |
| forced submits | 0 | 0 |
| format errors (total) | 0 | 0 |
| tokens agent in/out | 1000/100 | 1400/140 |
| tokens user-sim in/out | 100/10 | 0/0 |
| est. cost USD (list price) | 0.0001 | 0.0001 |
| wall clock | wall_clock_seconds=134 | wall_clock_seconds=134 |
| pool ops gen/next/view/drop/add | 0/0/0/0/0 | 10/0/0/0/0 |
| LEAKS (must be 0) | 0 | 0 |

**WARNING: some samples hit API errors or did not finish; the metrics above include them. Do not interpret as method results.**

## Failure categories (heuristic)

- baseline: INCOMPLETE_run_stopped=10
- planpool: INCOMPLETE_run_stopped=10

## Paired outcomes (baseline vs planpool, n=10)

- both succeed: 0 []
- only baseline: 0 []
- only planpool: 0 []
- both fail: 10 ['alien_4', 'archeology_4', 'crypto_4', 'disaster_10', 'gaming_2', 'insider_5', 'insider_8', 'museum_4', 'museum_8', 'vaccine_6']
