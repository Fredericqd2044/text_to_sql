# Batch report: dryrun_dev80_3m

```
exp=dryrun_dev80_3m split=dev
source=mini_interact_dev.jsonl sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
selection=splits/dev_all80.txt subset_sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
code_tag=planpool-opt-v1 commit=d33c3769212d3b9628c3b5b0678516b071735146
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
patience=6 max_turns=60 threads=4 methods=baseline planpool planpool_v1 sequential=0
dbs=alien archeology crypto disaster gaming insider museum vaccine
started=2026-12-12T22:39:36Z
finished=2026-12-12T22:40:12Z
```

Reference source: OFFICIAL (teammate-provided official Mini-Interact GT)
gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself, or known data defects (splits/split_validation.json); success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv

| metric | baseline | planpool | planpool_v1 |
|---|---|---|---|
| n | 80 | 80 | 80 |
| INVALID (API error in trace) / stopped early | 0 / 0 | 0 / 0 | 0 / 0 |
| ended at max_turns | 0 | 0 | 0 |
| success rate | 0.000 (0) | 0.000 (0) | 0.000 (0) |
| success rate (GT-evaluable only) | 0.000 (n=76) | 0.000 (n=76) | 0.000 (n=76) |
| mean questions to user | 1.00 | 1.00 | 1.00 |
| mean ambiguity recall (encoder proxy) | 0.000 | 0.000 | 0.000 |
| mean turns | 7.0 | 8.0 | 8.0 |
| mean budget used | 19.9 | 19.9 | 19.9 |
| forced submits | 80 | 80 | 80 |
| format errors (total) | 0 | 0 | 0 |
| tokens agent in/out | 1602890/11140 | 2034141/12740 | 2477341/12740 |
| tokens user-sim in/out | 533797/3200 | 533637/3200 | 533637/3200 |
| est. cost USD (list price) | 0.1894 | 0.2254 | 0.2622 |
| wall clock | wall_clock_seconds=35 | wall_clock_seconds=33 | wall_clock_seconds=36 |
| pool ops gen/next/view/drop/add | 0/0/0/0/0 | 80/80/0/0/0 | 80/80/0/0/0 |
| LEAKS (must be 0) | 0 | 0 | 0 |

## Failure categories (heuristic)

- baseline: wrong_result_budget_exhausted=80
- planpool: wrong_result_budget_exhausted=80
- planpool_v1: wrong_result_budget_exhausted=80
