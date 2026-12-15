# Batch report: dev80_v1p14

```
exp=dev80_v1p14 split=dev
source=mini_interact_dev.jsonl sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
selection=<all> subset_sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
code_tag=planpool-fixed-v1 code_tree=5742a98358b89800351cfef9345ec645e2abc902 repo_commit=f679b3c2bbed76f54a3716954180ee15ad047cce
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
harness_fixes=1
patience=14 max_turns=60 threads=4 methods=planpool_v1 sequential=0
dbs=alien archeology crypto disaster gaming insider museum vaccine
started=2026-12-14T15:08:41Z
finished=2026-12-14T17:18:50Z
```

Reference source: OFFICIAL (teammate-provided official Mini-Interact GT)
gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself, or known data defects (splits/split_validation.json); success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv

| metric | planpool_v1 |
|---|---|
| n | 80 |
| INVALID (API error in trace) / stopped early | 0 / 0 |
| ended at max_turns | 3 |
| success rate | 0.212 (17) |
| success rate (GT-evaluable only) | 0.224 (n=76) |
| mean questions to user | 3.65 |
| mean ambiguity recall (encoder proxy) | 0.608 |
| mean turns | 27.1 |
| mean budget used | 26.2 |
| forced submits | 61 |
| format errors (total) | 1 |
| tokens agent in/out | 40025476/1313109 |
| tokens user-sim in/out | 2197150/81717 |
| est. cost USD (list price) | 3.7429 |
| wall clock | wall_clock_seconds=7809 |
| pool ops gen/next/view/drop/add | 84/292/4/3/61 |
| LEAKS (must be 0) | 0 |

## Failure categories (heuristic)

- planpool_v1: wrong_result_budget_exhausted=60, success=17, max_turns_reached=3
