# Batch report: pilot10_v3

```
exp=pilot10_v3 split=dev
source=mini_interact_dev.jsonl sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
selection=splits/dev_pilot10.txt subset_sha256=5b07a4e57df335b80466c620ea6deec259380c1a02c6b779f6271c6d079e2841
code_tag=planpool-opt-v1 commit=d33c3769212d3b9628c3b5b0678516b071735146
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
patience=6 max_turns=60 threads=4 methods=baseline planpool planpool_v1 sequential=0
dbs=alien archeology crypto disaster gaming insider museum vaccine
started=2026-12-12T22:23:18Z
finished=2026-12-12T22:28:34Z
```

Reference source: OFFICIAL (teammate-provided official Mini-Interact GT)
gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself, or known data defects (splits/split_validation.json); success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv

| metric | baseline | planpool | planpool_v1 |
|---|---|---|---|
| n | 10 | 10 | 10 |
| INVALID (API error in trace) / stopped early | 0 / 0 | 0 / 0 | 0 / 0 |
| ended at max_turns | 0 | 0 | 0 |
| success rate | 0.200 (2) | 0.100 (1) | 0.200 (2) |
| success rate (GT-evaluable only) | 0.200 (n=10) | 0.100 (n=10) | 0.200 (n=10) |
| mean questions to user | 1.00 | 2.50 | 4.30 |
| mean ambiguity recall (encoder proxy) | 0.217 | 0.450 | 0.633 |
| mean turns | 21.4 | 25.2 | 17.9 |
| mean budget used | 20.4 | 21.5 | 19.6 |
| forced submits | 9 | 10 | 8 |
| format errors (total) | 0 | 0 | 0 |
| tokens agent in/out | 2513063/112215 | 3177433/112157 | 2228770/81786 |
| tokens user-sim in/out | 73933/4107 | 196863/6936 | 327185/12972 |
| est. cost USD (list price) | 0.2317 | 0.3006 | 0.2342 |
| wall clock | wall_clock_seconds=189 | wall_clock_seconds=316 | wall_clock_seconds=240 |
| pool ops gen/next/view/drop/add | 0/0/0/0/0 | 10/25/0/0/3 | 10/43/0/2/14 |
| LEAKS (must be 0) | 0 | 0 | 0 |

## Failure categories (heuristic)

- baseline: wrong_result_budget_exhausted=8, success=2
- planpool: wrong_result_budget_exhausted=7, no_submission=2, success=1
- planpool_v1: wrong_result_budget_exhausted=8, success=2
