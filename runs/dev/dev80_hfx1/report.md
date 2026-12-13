# Batch report: dev80_hfx1

```
exp=dev80_hfx1 split=dev
source=mini_interact_dev.jsonl sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
selection=<all> subset_sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
code_tag=harness-fixes-v1 commit=9578b6cfa954de57e332eed2d77ce1a041c1da70
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
harness_fixes=1
patience=6 max_turns=60 threads=4 methods=baseline planpool planpool_v1 sequential=0
dbs=alien archeology crypto disaster gaming insider museum vaccine
started=2026-12-13T14:40:29Z
finished=2026-12-13T15:17:23Z
```

Reference source: OFFICIAL (teammate-provided official Mini-Interact GT)
gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself, or known data defects (splits/split_validation.json); success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv

| metric | baseline | planpool | planpool_v1 |
|---|---|---|---|
| n | 80 | 80 | 80 |
| INVALID (API error in trace) / stopped early | 0 / 0 | 0 / 0 | 0 / 0 |
| ended at max_turns | 0 | 0 | 0 |
| success rate | 0.125 (10) | 0.138 (11) | 0.138 (11) |
| success rate (GT-evaluable only) | 0.132 (n=76) | 0.145 (n=76) | 0.145 (n=76) |
| mean questions to user | 1.30 | 2.14 | 3.25 |
| mean ambiguity recall (encoder proxy) | 0.269 | 0.450 | 0.546 |
| mean turns | 20.1 | 22.3 | 21.5 |
| mean budget used | 20.0 | 20.3 | 20.4 |
| forced submits | 72 | 70 | 72 |
| format errors (total) | 2 | 4 | 2 |
| tokens agent in/out | 20933670/938340 | 23690718/863723 | 23274884/736068 |
| tokens user-sim in/out | 763131/31010 | 1262713/46474 | 1955182/74987 |
| est. cost USD (list price) | 1.9438 | 2.2212 | 2.2547 |
| wall clock | wall_clock_seconds=1867 | wall_clock_seconds=1945 | wall_clock_seconds=2214 |
| pool ops gen/next/view/drop/add | 0/0/0/0/0 | 79/171/1/0/11 | 81/260/0/9/68 |
| LEAKS (must be 0) | 0 | 0 | 0 |

## Failure categories (heuristic)

- baseline: wrong_result_budget_exhausted=69, success=10, no_submission=1
- planpool: wrong_result_budget_exhausted=66, success=11, no_submission=3
- planpool_v1: wrong_result_budget_exhausted=65, success=11, no_submission=4
