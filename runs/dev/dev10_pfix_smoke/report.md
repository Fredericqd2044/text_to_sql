# Batch report: dev10_pfix_smoke

```
exp=dev10_pfix_smoke split=dev
source=mini_interact_dev.jsonl sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
selection=splits/dev_smoke10_pfix.txt subset_sha256=23d3d26e1a50aa1ebc97bce48f580b240fef38d79cb0726c673eb3ae68ee97c2
code_tag=planpool-fixed-v1 code_tree=5742a98358b89800351cfef9345ec645e2abc902 repo_commit=2f50ee6e688000ac7958dee166872953695604d5
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
harness_fixes=1
patience=6 max_turns=60 threads=4 methods=planpool_fixed sequential=0
dbs=alien archeology crypto disaster gaming insider museum vaccine
started=2026-12-14T02:43:08Z
finished=2026-12-14T02:57:09Z
```

Reference source: OFFICIAL (teammate-provided official Mini-Interact GT)
gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself, or known data defects (splits/split_validation.json); success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv

| metric | planpool_fixed |
|---|---|
| n | 10 |
| INVALID (API error in trace) / stopped early | 0 / 0 |
| ended at max_turns | 0 |
| success rate | 0.100 (1) |
| success rate (GT-evaluable only) | 0.100 (n=10) |
| mean questions to user | 2.70 |
| mean ambiguity recall (encoder proxy) | 0.518 |
| mean turns | 17.9 |
| mean budget used | 19.5 |
| forced submits | 9 |
| format errors (total) | 0 |
| tokens agent in/out | 2499841/96989 |
| tokens user-sim in/out | 196635/7615 |
| est. cost USD (list price) | 0.2428 |
| wall clock | wall_clock_seconds=841 |
| pool ops gen/next/view/drop/add | 9/27/0/0/5 |
| LEAKS (must be 0) | 0 |

## Failure categories (heuristic)

- planpool_fixed: wrong_result_budget_exhausted=9, success=1
